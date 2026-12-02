from datetime import timedelta
from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy import text

from app.core.errors import AppError
from app.core.security import csrf_token, hash_password, new_token, token_hash, verify_password
from app.db.session import open_session
from app.modules.auth.identity import (check_identity, confirmed_subject, identity_client,
                                       provider_error, revoke_provider_session)
from app.modules.auth.schemas import StaffSignup, StaffVerification
from app.modules.auth.service import check_preauth, lock_login_windows, record_failure
from app.modules.auth.schemas import ChangePasswordInput, LoginInput, SetupInput
from app.modules.auth.service import (
    PREAUTH_COOKIE, SESSION_COOKIE, authenticate, csrf_secret, require_manager, require_origin,
)

router = APIRouter(prefix="/auth", tags=["auth"])
ACTIVE_STAFF_ADMIN = text("SELECT 1 FROM kamartha.managers WHERE is_active AND is_staff_admin LIMIT 1")


def set_cookie(response, request, name, value):
    response.set_cookie(name, value, httponly=True, secure=request.app.state.settings.environment == "production",
                        samesite="lax", path="/")


def envelope(request, data):
    return {"data": data, "request_id": request.state.request_id}


@router.get("/csrf")
def csrf(request: Request, response: Response):
    session = request.cookies.get(SESSION_COOKIE)
    if session:
        try:
            require_manager(request)
        except AppError as exc:
            if exc.status != 401:
                raise
            response.delete_cookie(SESSION_COOKIE, path="/")
        else:
            return envelope(request, {"csrf_token": csrf_token(session, csrf_secret(request))})
    raw, token = new_token(), new_token()
    with open_session(request) as db, db.begin():
        setup_available = bool(request.app.state.settings.setup_code_hash) and (
            db.execute(text("SELECT 1 FROM kamartha.managers LIMIT 1")).first() is None
        )
        registration_available = request.app.state.settings.staff_registration_enabled and (
            db.scalar(ACTIVE_STAFF_ADMIN) is not None
        )
        db.execute(text("""
            INSERT INTO kamartha.preauth_sessions(token_hash,csrf_token_hash,expires_at)
            VALUES (:token,:csrf,:expires)
        """), {"token": token_hash(raw), "csrf": token_hash(token),
               "expires": request.app.state.clock.now() + timedelta(minutes=15)})
    set_cookie(response, request, PREAUTH_COOKIE, raw)
    return envelope(request, {"csrf_token": token, "setup_available": setup_available,
                              "registration_available": registration_available})


@router.post("/setup", dependencies=[Depends(require_origin)], status_code=201)
def setup(payload: SetupInput, request: Request, response: Response):
    data, _ = authenticate(request, payload, setup=True)
    response.delete_cookie(PREAUTH_COOKIE, path="/")
    return envelope(request, data)


@router.post("/login", dependencies=[Depends(require_origin)])
def login(payload: LoginInput, request: Request, response: Response):
    data, raw = authenticate(request, payload)
    set_cookie(response, request, SESSION_COOKIE, raw)
    response.delete_cookie(PREAUTH_COOKIE, path="/")
    return envelope(request, data)


@router.get("/me")
def me(request: Request, manager=Depends(require_manager)):
    with open_session(request) as db:
        mode = db.execute(text("SELECT mode FROM kamartha.app_settings WHERE id=1")).scalar_one()
    return envelope(request, {"id": str(manager["manager_id"]), "username": manager["username"], "mode": mode, "is_staff_admin": manager["is_staff_admin"]})


@router.post("/logout")
def logout(request: Request, response: Response, manager=Depends(require_manager)):
    with open_session(request) as db, db.begin():
        db.execute(text("UPDATE kamartha.sessions SET revoked_at=:now WHERE id=:id"),
                   {"now": request.app.state.clock.now(), "id": manager["session_id"]})
    response.delete_cookie(SESSION_COOKIE, path="/")
    return envelope(request, {"logged_out": True})


@router.post("/change-password")
def change_password(payload: ChangePasswordInput, request: Request, response: Response,
                    manager=Depends(require_manager)):
    with open_session(request) as db, db.begin():
        row = db.execute(text("SELECT * FROM kamartha.managers WHERE id=:id FOR UPDATE"),
                         {"id": manager["manager_id"]}).mappings().one()
        if row.get("supabase_auth_id"):
            valid = check_identity(request.app.state.settings, row, payload.old_password, payload.password)
        elif row.get("auth_subject"):
            valid = False
        else:
            valid = verify_password(payload.old_password, row["password_hash"])
        if not valid:
            raise AppError("PASSWORD_REJECTED", "Password lama salah.", 422)
        now = request.app.state.clock.now()
        db.execute(text("UPDATE kamartha.managers SET password_hash=:hash,password_changed_at=:now WHERE id=:id"),
                   {"hash": row["password_hash"] if row.get("supabase_auth_id") else hash_password(payload.password), "now": now, "id": manager["manager_id"]})
        db.execute(text("UPDATE kamartha.sessions SET revoked_at=:now WHERE manager_id=:id AND revoked_at IS NULL"),
                   {"now": now, "id": manager["manager_id"]})
    response.delete_cookie(SESSION_COOKIE, path="/")
    return envelope(request, {"login_required": True})

def count_registration_attempt(request):
    if not request.app.state.settings.staff_registration_enabled:
        raise AppError('REGISTRATION_DISABLED', 'Pendaftaran staf belum tersedia.', 503)
    with open_session(request) as db, db.begin():
        preauth = check_preauth(db, request)
        record_failure(db, request, lock_login_windows(db, request))
        db.execute(text('DELETE FROM kamartha.preauth_sessions WHERE id=:id'), {'id': preauth})


def check_registration_available(db, payload):
    if db.scalar(ACTIVE_STAFF_ADMIN) is None:
        raise AppError('REGISTRATION_DISABLED', 'Pendaftaran tersedia setelah admin disiapkan.', 503)
    if db.scalar(text("""SELECT 1 FROM kamartha.managers
        WHERE username_normalized=:username OR staff_whatsapp_number=:phone"""),
        {'username': payload.username.lower(), 'phone': payload.whatsapp_number}):
        raise AppError('REGISTRATION_CONFLICT', 'Gunakan username atau nomor HP lain.', 409)


@router.post('/register', dependencies=[Depends(require_origin)], status_code=202)
def register(payload: StaffSignup, request: Request):
    count_registration_attempt(request)
    with open_session(request) as db:
        check_registration_available(db, payload)
    with identity_client(request.app.state.settings) as client:
        response = client.post('otp', json={'phone': payload.whatsapp_number, 'create_user': True})
        if not response.is_success:
            provider_error(response, 'OTP_REJECTED', 'Kode verifikasi belum bisa dikirim.')
    return envelope(request, {'status': 'VERIFICATION_REQUIRED'})


@router.post('/verify-phone', dependencies=[Depends(require_origin)], status_code=201)
def verify_phone(payload: StaffVerification, request: Request):
    count_registration_attempt(request)
    with open_session(request) as db, db.begin():
        # Serialize provisioning for the same number without locking business operations.
        db.execute(text("SELECT pg_advisory_xact_lock(hashtextextended(:phone, 0))"),
                   {'phone': payload.whatsapp_number})
        check_registration_available(db, payload)
        with identity_client(request.app.state.settings) as client:
            response = client.post('verify', json={
                'type': 'sms', 'phone': payload.whatsapp_number, 'token': payload.code,
            })
            if not response.is_success:
                provider_error(response, 'OTP_REJECTED', 'Kode tidak sah atau sudah kedaluwarsa.')
            session = response.json()
            headers = {'Authorization': 'Bearer ' + session['access_token']}
            try:
                subject = confirmed_subject(session['user'], payload.whatsapp_number)
                if subject is None:
                    raise AppError('OTP_REJECTED', 'Nomor HP belum terverifikasi.', 422)
                if db.scalar(text('SELECT 1 FROM kamartha.managers WHERE supabase_auth_id=:id'), {'id': subject}):
                    raise AppError('REGISTRATION_CONFLICT', 'Nomor HP sudah terdaftar.', 409)
                updated = client.put('user', headers=headers, json={
                    'password': payload.password, 'data': {'name': payload.name},
                })
                if not updated.is_success:
                    provider_error(updated, 'PASSWORD_REJECTED', 'Password belum dapat disimpan. Minta kode baru.')
            finally:
                revoke_provider_session(client, headers)
        db.execute(text("""INSERT INTO kamartha.managers
            (username,username_normalized,password_hash,supabase_auth_id,is_active,password_changed_at,staff_whatsapp_number)
            VALUES (:username,:normalized,'supabase-auth',:subject,false,:now,:phone)"""),
            {'username': payload.username, 'normalized': payload.username.lower(), 'subject': subject,
             'now': request.app.state.clock.now(), 'phone': payload.whatsapp_number})
    return envelope(request, {'status': 'PENDING'})


def staff_admin(manager=Depends(require_manager)):
    if not manager['is_staff_admin']:
        raise AppError('FORBIDDEN', 'Akses admin diperlukan.', 403)
    return manager


@router.get('/staff')
def staff(request: Request, manager=Depends(staff_admin)):
    with open_session(request) as db:
        rows = db.execute(text("""SELECT id,username,staff_whatsapp_number AS whatsapp_number FROM kamartha.managers
            WHERE supabase_auth_id IS NOT NULL AND NOT is_active ORDER BY created_at""")).mappings().all()
        return envelope(request, {'items': [dict(row) for row in rows]})


@router.post('/staff/{staff_id}/approve')
def approve(staff_id: UUID, request: Request, manager=Depends(staff_admin)):
    with open_session(request) as db, db.begin():
        if not db.scalar(text("""UPDATE kamartha.managers SET is_active=true WHERE id=:id
                   AND supabase_auth_id IS NOT NULL RETURNING id"""), {'id': staff_id}):
            raise AppError('NOT_FOUND', 'Akun staf tidak ditemukan.', 404)
    return envelope(request, {'approved': True})
