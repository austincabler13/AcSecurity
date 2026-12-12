if __package__:
    from .scanner import main
else:
    from scanner import main

if __name__ == "__main__":
    raise SystemExit(main())
