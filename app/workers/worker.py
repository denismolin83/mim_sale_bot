"""Worker process entrypoint."""

import subprocess


def main() -> None:
    """Run ARQ worker via module path."""
    subprocess.run(["arq", "app.workers.tasks.WorkerSettings"], check=True)


if __name__ == "__main__":
    main()
