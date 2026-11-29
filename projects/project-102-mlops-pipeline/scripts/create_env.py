import argparse
import base64
import secrets
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent.parent
ENV_EXAMPLE = PROJECT_DIR / ".env.example"
ENV_FILE = PROJECT_DIR / ".env"


def create_env(force: bool = False) -> None:
    if not ENV_EXAMPLE.is_file():
        raise FileNotFoundError(f"Missing environment template: {ENV_EXAMPLE}")

    if ENV_FILE.exists() and not force:
        raise FileExistsError(
            f"{ENV_FILE} already exists. Review it before using --force, "
            "because --force replaces its secrets."
        )

    content = ENV_EXAMPLE.read_text(encoding="utf-8")
    required_placeholders = (
        "<generate-with-python-cryptography-fernet>",
        "<generate-random-secret>",
    )
    missing = [value for value in required_placeholders if value not in content]
    if missing:
        raise ValueError(
            f"Environment template is missing placeholders: {', '.join(missing)}"
        )

    fernet_key = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode("ascii")
    webserver_secret = secrets.token_urlsafe(48)
    content = content.replace(required_placeholders[0], fernet_key)
    content = content.replace(required_placeholders[1], webserver_secret)

    ENV_FILE.write_text(content, encoding="utf-8")
    print(f"Created {ENV_FILE}. Its generated secrets were not printed.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create a local Project 102 .env file with generated Airflow secrets."
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Replace an existing .env file and rotate its generated secrets.",
    )
    args = parser.parse_args()
    create_env(force=args.force)


if __name__ == "__main__":
    main()
