import asyncio
from typing import Any
from pydantic import BaseModel

from swerex.deployment.docker import DockerDeployment
from swerex.runtime.abstract import Command


class EnvironmentConfig(BaseModel):
    image: str
    cwd: str = "/"
    timeout: int = 30
    deployment_extra_kwargs: dict[str, Any] = {}


class Environment:
    def __init__(
            self, **kwargs
    ):
        self.config = EnvironmentConfig(**kwargs)
        self.deployment = DockerDeployment(
            image=self.config.image,
            **self.config.deployment_extra_kwargs
        )
        asyncio.run(self.deployment.start())

    def execute(self, action: dict, cwd: str = "", *, timeout: int | None = None) -> dict[str, Any]:
        command = action.get("command", "")
        try:
            result = asyncio.run(
                self.deployment.runtime.execute(
                    Command(
                        command=command,
                        shell=True,
                        check=False,
                        cwd=cwd or self.config.cwd,
                        timeout=timeout or self.config.timeout,
                        merge_output_streams=True,
                    )
                )
            )
            output = {"output": result.stdout, "returncode": result.exit_code, "exception_info": ""}

        except Exception as e:
            output = {
                "output": str(e) if str(e) else "",
                "returncode": -1,
                "exception_info": f"An error while executing the command: {e}",
                "extra": {"exception_type:": type(e).__name__, "exception": str(e)},
            }

        return output


