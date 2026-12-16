import json

from litestar import Litestar, get, post
from litestar.openapi import OpenAPIConfig
from litestar.openapi.plugins import RedocRenderPlugin
from litestar.params import JSONBody
from pydantic import BaseModel, ConfigDict, Field

from agent.encrpytion import init
from agent.helper import check_agent, check_initialization


class Init_PARAMS(BaseModel):
    model_config = ConfigDict(extra="forbid")

    amnt_of_shares: int = Field(ge=3)
    req_amnt_of_shares: int = Field(ge=1)

@get("/health")
def api_health() -> dict[str, bool | str]:
    response = {
        "initialized": check_initialization(),
        "api": "healthy",
        "agent": check_agent()
    }

    return response

@post("/init")
def api_init(data: JSONBody[Init_PARAMS]) -> list[str] | dict[str, str] | str:
    if data.req_amnt_of_shares > data.amnt_of_shares:
        return {"error": "req_amnt_of_shares cannot be greater than amnt_of_shares."}
    try:
        shares = init(amnt_of_shares=data.amnt_of_shares, required_amnt_of_shares=data.req_amnt_of_shares)
        json_response = {
            "shares": list(shares[0].get_shares()),
            "root_token": shares[1]
        }

        return json.dumps(json_response, indent=2)

    except FileExistsError:
        return {"error": "System already initialized."}
    except Exception as E: # TODO: Add more specific exception handling
        print(E)


app = Litestar(
    [api_init, api_health],
    openapi_config = OpenAPIConfig(
        title = "KMS API",
        version = "0.0.1",
        render_plugins=([RedocRenderPlugin(
            version="2.5.4",
            js_url="https://unpkg.com/redoc@2.5.4/bundles/redoc.standalone.js"
        )]),
    )
)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)