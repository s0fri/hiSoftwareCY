import sys

from . import cli


def main():
    if len(sys.argv) == 1:
        from .gui import main as gui_main
        gui_main()
        return 0
    args = cli.build_parser().parse_args()
    if not (args.all or args.hotspot or args.ssid):
        cli.build_parser().error("give --hotspot, --all, or --ssid")
    return cli.run(args)


if __name__ == "__main__":
    sys.exit(main())
