import argparse
import sys

from repopilot.agent import generate_tests_with_llm, review_file_with_llm, run_agent, run_agent_full_llm, run_agent_loop, run_agent_with_llm_summary, suggest_patch_with_llm
from repopilot.tools import list_files, read_file, search_code


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(prog="repopilot", description="Minimal CLI tools for a coding agent.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list", help="List project text/code files.")
    list_parser.add_argument("path", nargs="?", default=".")

    read_parser = subparsers.add_parser("read", help="Read a text/code file.")
    read_parser.add_argument("path")

    search_parser = subparsers.add_parser("search", help="Search text/code files.")
    search_parser.add_argument("query")
    search_parser.add_argument("path", nargs="?", default=".")

    ask_parser = subparsers.add_parser("ask", help="Ask the rule-based mini agent.")
    ask_parser.add_argument("question")

    ask_llm_parser = subparsers.add_parser("ask-llm", help="Ask the mini agent and summarize with DeepSeek.")
    ask_llm_parser.add_argument("question")

    ask_full_parser = subparsers.add_parser("ask-full", help="Ask the mini agent with DeepSeek routing and summary.")
    ask_full_parser.add_argument("question")

    ask_loop_parser = subparsers.add_parser("ask-loop", help="Ask the multi-step DeepSeek agent loop.")
    ask_loop_parser.add_argument("question")
    ask_loop_parser.add_argument("--max-steps", type=int, default=4)

    review_parser = subparsers.add_parser("review", help="Review a source file with DeepSeek.")
    review_parser.add_argument("path")

    generate_tests_parser = subparsers.add_parser("generate-tests", help="Generate unit test plan and examples.")
    generate_tests_parser.add_argument("path")

    suggest_patch_parser = subparsers.add_parser("suggest-patch", help="Suggest a reviewable patch without applying it.")
    suggest_patch_parser.add_argument("path")
    suggest_patch_parser.add_argument("--goal", default=None)

    args = parser.parse_args()

    if args.command == "list":
        try:
            for file in list_files(args.path):
                print(file)
        except (ValueError, FileNotFoundError) as error:
            print(f"Error: {error}", file=sys.stderr)
            raise SystemExit(1)
    elif args.command == "read":
        try:
            print(read_file(args.path))
        except (ValueError, FileNotFoundError) as error:
            print(f"Error: {error}", file=sys.stderr)
            raise SystemExit(1)
    elif args.command == "search":
        try:
            for match in search_code(args.query, args.path):
                print(match)
        except (ValueError, FileNotFoundError) as error:
            print(f"Error: {error}", file=sys.stderr)
            raise SystemExit(1)
    elif args.command == "ask":
        print(run_agent(args.question))
    elif args.command == "ask-llm":
        try:
            print(run_agent_with_llm_summary(args.question))
        except (RuntimeError, ValueError) as error:
            print(f"Error: {error}", file=sys.stderr)
            raise SystemExit(1)
    elif args.command == "ask-full":
        try:
            print(run_agent_full_llm(args.question))
        except (RuntimeError, ValueError) as error:
            print(f"Error: {error}", file=sys.stderr)
            raise SystemExit(1)
    elif args.command == "ask-loop":
        try:
            print(run_agent_loop(args.question, max_steps=args.max_steps))
        except (RuntimeError, ValueError) as error:
            print(f"Error: {error}", file=sys.stderr)
            raise SystemExit(1)
    elif args.command == "review":
        try:
            print(review_file_with_llm(args.path))
        except (RuntimeError, ValueError, FileNotFoundError) as error:
            print(f"Error: {error}", file=sys.stderr)
            raise SystemExit(1)
    elif args.command == "generate-tests":
        try:
            print(generate_tests_with_llm(args.path))
        except (RuntimeError, ValueError, FileNotFoundError) as error:
            print(f"Error: {error}", file=sys.stderr)
            raise SystemExit(1)
    elif args.command == "suggest-patch":
        try:
            print(suggest_patch_with_llm(args.path, goal=args.goal))
        except (RuntimeError, ValueError, FileNotFoundError) as error:
            print(f"Error: {error}", file=sys.stderr)
            raise SystemExit(1)


if __name__ == "__main__":
    main()
