import argparse

from repository import Repository
#from commands.init import init
from commands.add import add
from commands.commit import commit
from commands.checkout import checkout
from commands.log import log





def main():
    parser = argparse.ArgumentParser(prog="tinygit")

    sub = parser.add_subparsers(dest="command")

    sub.add_parser("init")
    sub.add_parser("log")
    add_parser = sub.add_parser("add")
    add_parser.add_argument("file")

    commit_parser = sub.add_parser("commit")
    commit_parser.add_argument("message")

    checkout_parser = sub.add_parser("checkout")
    checkout_parser.add_argument("commit_oid")
    
    args = parser.parse_args()

    if args.command == "init":
        Repository.init()
        print("Repository initialized.")

    elif args.command == "add":
        add(args.file)

    elif args.command == "commit":
        repo = Repository.find()
        oid = commit(repo, args.message)
        print("Committed:", oid)

    elif args.command == "checkout":
        repo = Repository.find()
        checkout(repo, args.commit_oid)
        print("Checked out", args.commit_oid)

    elif args.command == "log":
        repo = Repository.find()
        log(repo)

    else:
        parser.print_help()


if __name__ == "__main__":
    main()