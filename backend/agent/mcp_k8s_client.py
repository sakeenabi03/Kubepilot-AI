import asyncio
import os
import shutil
import sys


class K8sMCPClient:
    def __init__(self, kubeconfig: str | None = None, timeout: int = 120):
        self.kubeconfig = kubeconfig
        self.timeout = timeout

    async def __aenter__(self):
        # Startup diagnostic — tell the user immediately if kubectl is missing
        kubectl_path = shutil.which("kubectl")
        if not kubectl_path:
            print("[K8S] WARNING: kubectl not found in PATH", file=sys.stderr)
        else:
            print(f"[K8S] kubectl found at: {kubectl_path}", file=sys.stderr)

        # Check if kubeconfig is reachable
        kc = self.kubeconfig or os.environ.get("KUBECONFIG")
        if kc:
            print(f"[K8S] Using KUBECONFIG={kc}", file=sys.stderr)
        else:
            default_kc = os.path.expanduser("~/.kube/config")
            exists = os.path.exists(default_kc)
            print(f"[K8S] Default kubeconfig {default_kc} exists: {exists}",
                  file=sys.stderr)
        return self

    async def __aexit__(self, *args):
        return False

    async def run_kubectl(self, command: str, timeout: int | None = None) -> str:
        timeout = timeout or self.timeout
        args = ["kubectl"] + command.split()
        env = os.environ.copy()
        if self.kubeconfig:
            env["KUBECONFIG"] = self.kubeconfig

        try:
            proc = await asyncio.create_subprocess_exec(
                *args,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=env,
            )
            try:
                stdout, stderr = await asyncio.wait_for(
                    proc.communicate(), timeout=timeout
                )
            except asyncio.TimeoutError:
                proc.kill()
                return f"[TIMEOUT] kubectl {command} exceeded {timeout}s"

            out = stdout.decode(errors="replace").strip()
            err = stderr.decode(errors="replace").strip()
            if proc.returncode != 0:
                # Log full error to server console for debugging
                print(f"[K8S] FAILED: kubectl {command}\n"
                      f"  rc={proc.returncode}\n"
                      f"  stderr={err}\n"
                      f"  stdout={out}", file=sys.stderr)
                return f"[ERROR rc={proc.returncode}] {err or out}"
            return out or "(empty output)"
        except FileNotFoundError:
            msg = "[ERROR] kubectl not found in PATH. Install kubectl and ensure it is on PATH."
            print(f"[K8S] {msg}", file=sys.stderr)
            return msg
        except Exception as e:
            msg = f"[ERROR] {type(e).__name__}: {e}"
            print(f"[K8S] {msg}", file=sys.stderr)
            return msg