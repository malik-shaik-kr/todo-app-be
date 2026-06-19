from sanic.response import JSONResponse, json


def success(data, status: int = 200) -> JSONResponse:
    return json({"success": True, "data": data}, status=status)


def error(message: str, status: int = 400) -> JSONResponse:
    return json({"success": False, "error": message}, status=status)
