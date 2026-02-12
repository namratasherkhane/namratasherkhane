import argparse
from dotenv import load_dotenv

from src.config import ProjectConfig
from src.agent.runner import SocialAgent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="BFSI social media agent")
    parser.add_argument("platform", help="Platform: linkedin | instagram | x")
    parser.add_argument("request", help="Content request, e.g., 'promote festival loan offer'")
    parser.add_argument("--no-news", action="store_true", help="Disable news snippets")
    parser.add_argument("--no-save", action="store_true", help="Do not save draft to disk")
    return parser.parse_args()


def main() -> None:
    load_dotenv()
    args = parse_args()
    cfg = ProjectConfig.load()
    agent = SocialAgent(cfg)
    output = agent.generate_post(
        platform=args.platform,
        request=args.request,
        include_news=not args.no_news,
        save=not args.no_save,
    )
    print(output)


if __name__ == "__main__":
    main()
