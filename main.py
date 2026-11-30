"""FRAME DROP 실행 진입점.

    python main.py [--version v1] [--seed 42] [--dev]

--bench, --profile은 M3에서 추가한다.
"""
import argparse

from engine import SUPPORTED_VERSIONS


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="FRAME DROP")
    parser.add_argument("--version", default="v1", choices=SUPPORTED_VERSIONS,
                        help="엔진 버전 (기본 v1)")
    parser.add_argument("--seed", type=int, default=None,
                        help="난수 시드. 주지 않으면 판마다 무작위")
    parser.add_argument("--dev", action="store_true",
                        help="개발용: F5로 다음 레벨까지 필요한 경험치 획득")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    from core.game import Game  # pygame 초기화는 인자 확인 뒤에

    Game(version=args.version, seed=args.seed, dev=args.dev).run()


if __name__ == "__main__":
    main()
