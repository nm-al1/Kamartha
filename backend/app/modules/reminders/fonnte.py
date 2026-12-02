import re

import httpx

from app.core.errors import AppError


class Fonnte:
    def __init__(self, settings):
        token = settings.fonnte_token
        self.token = token.get_secret_value().strip() if token else ''
        if not self.token or not re.fullmatch(r'[!-~]+', self.token) or ',' in self.token:
            raise AppError('WA_NOT_CONFIGURED', 'Siapkan satu token perangkat Fonnte di backend.', 503)

    def status(self):
        # Device connectivity is checked atomically by connectOnly on each submission.
        return {'state': 'CONFIGURED', 'ready': True}

    def send(self, key, number, message):
        try:
            response = httpx.post(
                'https://api.fonnte.com/send', headers={'Authorization': self.token},
                data={'target': number, 'message': message, 'connectOnly': 'true', 'countryCode': '0'},
                timeout=15, follow_redirects=False, trust_env=False,
            )
            response.raise_for_status()
            body = response.json()
        except (httpx.HTTPError, ValueError):
            return {'state': 'UNKNOWN'}
        if not isinstance(body, dict):
            return {'state': 'UNKNOWN'}
        if body.get('status', body.get('Status')) is False:
            return {'state': 'FAILED'}
        ids = body.get('id')
        if (body.get('status') is True and isinstance(ids, list) and len(ids) == 1
                and isinstance(ids[0], str) and re.fullmatch(r'[0-9]{1,64}', ids[0])):
            return {'state': 'ACCEPTED', 'message_id': ids[0]}
        return {'state': 'UNKNOWN'}
