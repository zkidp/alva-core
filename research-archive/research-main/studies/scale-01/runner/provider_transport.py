"""One HTTP POST per invocation. Construction never contacts any endpoint."""
import json
import hashlib
import socket
import urllib.error
import urllib.parse
import urllib.request

from local_scheduler import QuotaFault, UnconfirmedTimeout, provider_usage
from local_tool_service import InfrastructureFault, canonical


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, newurl):
        return None


class HTTPTransport:
    requires_ledger = True

    def __init__(self, endpoint, api_key):
        parsed = urllib.parse.urlsplit(endpoint)
        if parsed.scheme not in ("https", "http") or not parsed.netloc or parsed.username or parsed.password:
            raise ValueError("Absolute HTTP endpoint without embedded credentials required")
        if not isinstance(api_key, str) or not api_key or "\r" in api_key or "\n" in api_key:
            raise ValueError("Invalid API credential")
        self.endpoint, self._key = endpoint, api_key
        self.submitted_requests = 0
        self.receipts = []

    def __call__(self, payload, timeout):
        if timeout <= 0:
            raise ValueError("Positive request timeout required")
        request = urllib.request.Request(self.endpoint, data=canonical(payload), method="POST",
                                         headers={"Authorization": "Bearer " + self._key,
                                                  "Content-Type": "application/json"})
        self.submitted_requests += 1
        receipt = {"request_number": self.submitted_requests, "http_status": None}
        self.receipts.append(receipt)
        try:
            with urllib.request.build_opener(NoRedirect()).open(request, timeout=timeout) as response:
                receipt["http_status"] = response.status
                # JSON decoding is intentionally inside the same bounded call.
                value = json.load(response)
        except urllib.error.HTTPError as error:
            receipt["http_status"] = error.code
            fault = (QuotaFault("PROVIDER_QUOTA_HTTP_" + str(error.code)) if error.code in (402, 429)
                     else InfrastructureFault("PROVIDER_HTTP_" + str(error.code)))
            try:
                body = error.read(1048577)
                if len(body) <= 1048576:
                    fault.response_sha256 = hashlib.sha256(body).hexdigest()
                    receipt["response_sha256"] = fault.response_sha256
                    exact = json.loads(body)
                    if isinstance(exact, dict):
                        fault.usage = provider_usage(exact.get("usage"))
            except (OSError, ValueError):
                pass
            finally:
                error.close()
            raise fault from None
        except (TimeoutError, socket.timeout):
            raise UnconfirmedTimeout("PROVIDER_TIMEOUT_TERMINATION_UNCONFIRMED") from None
        except urllib.error.URLError as error:
            if isinstance(error.reason, (TimeoutError, socket.timeout)):
                raise UnconfirmedTimeout("PROVIDER_TIMEOUT_TERMINATION_UNCONFIRMED") from None
            raise InfrastructureFault("PROVIDER_TRANSPORT_OUTCOME_UNKNOWN") from None
        except (json.JSONDecodeError, UnicodeError):
            raise InfrastructureFault("PROVIDER_INVALID_JSON") from None
        except OSError:
            raise InfrastructureFault("PROVIDER_TRANSPORT_OUTCOME_UNKNOWN") from None
        if not isinstance(value, dict) or value.get("error"):
            raise InfrastructureFault("PROVIDER_ERROR_RESPONSE")
        return value
