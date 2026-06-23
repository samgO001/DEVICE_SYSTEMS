from fastapi import Response


def add_api_headers(response: Response, api_config: dict) -> None:
    response.headers["X-App-Name"] = api_config["app_name"]
    response.headers["X-API-Version"] = api_config["api_version"]
