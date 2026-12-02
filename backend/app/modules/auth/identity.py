from contextlib import contextmanager
from urllib.parse import urlsplit
from uuid import UUID

import httpx

from app.core.errors import AppError


@contextmanager
def identity_client(settings):
    origin = (settings.supabase_auth_url or settings.supabase_url or '').rstrip('/')
    url = urlsplit(origin)
    key = settings.supabase_auth_publishable_key
    local = settings.environment != 'production' and url.hostname in ('localhost', '127.0.0.1', '::1')
    if (not key or not url.hostname or url.username or url.password or url.path or url.query
            or url.fragment or (url.scheme != 'https' and not (local and url.scheme == 'http'))):
        raise AppError('AUTH_UNAVAILABLE', 'Layanan akun staf belum tersedia.', 503)
    try:
        with httpx.Client(base_url=origin + '/auth/v1/', headers={'apikey': key.get_secret_value()},
                          timeout=8, trust_env=False) as client:
            yield client
    except (httpx.RequestError, ValueError, KeyError, TypeError) as exc:
        raise AppError('AUTH_UNAVAILABLE', 'Layanan akun staf belum tersedia.', 503) from exc


def provider_error(response, code, message):
    if response.status_code == 429:
        raise AppError('AUTH_THROTTLED', 'Terlalu banyak percobaan. Coba lagi nanti.', 429)
    if response.status_code in (400, 401, 403, 422):
        raise AppError(code, message, 422)
    raise AppError('AUTH_UNAVAILABLE', 'Layanan akun staf belum tersedia.', 503)


def confirmed_subject(user, phone):
    if str(user.get('phone', '')).lstrip('+') == phone.lstrip('+') and user.get('phone_confirmed_at'):
        return UUID(user['id'])
    return None


def revoke_provider_session(client, headers, *, scope='local'):
    try:
        client.post('logout', params={'scope': scope}, headers=headers)
    except httpx.RequestError:
        pass


def check_identity(settings, row, password, new_password=None):
    phone = row['staff_whatsapp_number']
    with identity_client(settings) as client:
        response = client.post('token', params={'grant_type': 'password'},
                               json={'phone': phone, 'password': password})
        if response.status_code in (400, 401, 403, 422):
            return False
        if not response.is_success:
            provider_error(response, 'LOGIN_REJECTED', 'Username atau password salah.')
        session = response.json()
        headers = {'Authorization': 'Bearer ' + session['access_token']}
        scope = 'local'
        try:
            if confirmed_subject(session['user'], phone) != row['supabase_auth_id']:
                return False
            if new_password is not None:
                updated = client.put('user', headers=headers, json={'password': new_password})
                if not updated.is_success:
                    provider_error(updated, 'PASSWORD_REJECTED', 'Password belum dapat diubah.')
                scope = 'global'
            return True
        finally:
            revoke_provider_session(client, headers, scope=scope)
