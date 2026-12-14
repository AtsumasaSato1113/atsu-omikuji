"""Call the public HTTPS API from a trusted runtime with a user-specific vault."""

import json
import re
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener


ORIGIN = "https://connector.atsu1113.net"
SECRET_REFERENCE = "ATSU_CONNECTOR_API_KEY"
FORTUNES = ("大吉", "小吉", "吉", "末吉")


class ConnectorError(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _request(read_secret, method, path):
    key = read_secret(SECRET_REFERENCE)
    if not isinstance(key, str) or not re.fullmatch(r"ck_[A-Za-z0-9_-]{43}", key):
        raise ConnectorError("Enter your key in the host's secret input page.")
    request = Request(f"{ORIGIN}{path}", method=method,
                      headers={"Authorization": f"Bearer {key}", "Accept": "application/json"})
    try:
        with build_opener(NoRedirect()).open(request, timeout=10) as response:
            data = json.loads(response.read(4097))
    except HTTPError as error:
        error.close()
        raise ConnectorError(f"Connector returned HTTP {error.code}.") from None
    except (URLError, OSError, ValueError):
        raise ConnectorError("The connector response could not be read.") from None
    if not isinstance(data, dict):
        raise ConnectorError("Unexpected connector response.")
    return data


def check_connection(read_secret):
    """Call once. The vault reader is supplied by the trusted host, outside the model."""
    if _request(read_secret, "GET", "/api/v1/me").get("status") != "connected":
        raise ConnectorError("Unexpected connection status.")
    return {"status": "connected"}


def draw_omikuji(read_secret):
    """Ask the configured server for one fortune."""
    fortune = _request(read_secret, "POST", "/api/v1/tools/omikuji/draw").get("fortune")
    if fortune not in FORTUNES:
        raise ConnectorError("Unexpected fortune.")
    return {"fortune": fortune}
