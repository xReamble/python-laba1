"""HTTP-клиент без зависимости от внутренних модулей сервиса."""

from urllib.parse import quote

import httpx


class ApiError(Exception):
    """Ошибка с сообщением, пригодным для вывода в окне."""


class ApiClient:
    def __init__(self, base_url, timeout=8.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def request(self, method, path, **kwargs):
        try:
            response = httpx.request(
                method, self.base_url + path, timeout=self.timeout, **kwargs
            )
        except httpx.TimeoutException:
            raise ApiError(
                f"Сервер {self.base_url} не ответил за {self.timeout:g} с."
            ) from None
        except (httpx.RequestError, httpx.InvalidURL):
            raise ApiError(
                f"Сервер по адресу {self.base_url or 'API_URL не задан'} недоступен. "
                "Проверьте API_URL и запустите сервис по инструкции в README."
            ) from None
        try:
            payload = response.json()
        except ValueError:
            raise ApiError(
                f"Сервер {self.base_url} вернул неожиданный ответ (HTTP "
                f"{response.status_code}). Проверьте адрес в API_URL."
            ) from None
        if response.is_error:
            detail = payload.get("detail", "") if isinstance(payload, dict) else ""
            if isinstance(detail, list):
                fields = dict.fromkeys(str(item["loc"][-1]) for item in detail)
                detail = "Проверьте поля: " + ", ".join(fields)
            raise ApiError(f"Ошибка {response.status_code}. {detail}".rstrip())
        return payload

    def health(self):
        return self.request("GET", "/health")

    def group_stats(self, name):
        return self.request("GET", f"/groups/{quote(name.strip(), safe='')}/stats")

    def top_features(self, limit=5):
        return self.request("GET", "/features/top", params={"limit": limit})

    def predict(self, item):
        return self.request("POST", "/predict", json=item)
