"""FRAME DROP 실행 진입점.

    python main.py [--version v1] [--seed 42] [--dev]
    python main.py --bench [--version v1] [--seed 42] [--stages 100,500] [--profile]
"""
import argparse

from engine import SUPPORTED_VERSIONS


def parse_stages(text):
    """"100,500,1000" → (100, 500, 1000)"""
    try:
        stages = tuple(int(s) for s in text.split(",") if s.strip())
    except ValueError:
        raise argparse.ArgumentTypeError(f"쉼표로 나눈 정수여야 한다: {text}")
    if not stages or any(n <= 0 for n in stages):
        raise argparse.ArgumentTypeError(f"양의 정수가 하나 이상 있어야 한다: {text}")
    return stages


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="FRAME DROP")
    parser.add_argument("--version", default="v1", choices=SUPPORTED_VERSIONS,
                        help="엔진 버전 (기본 v1)")
    parser.add_argument("--seed", type=int, default=None,
                        help="난수 시드. 주지 않으면 판마다 무작위 (벤치마크는 42)")
    parser.add_argument("--dev", action="store_true",
                        help="개발용: F5로 다음 레벨까지 필요한 경험치 획득")
    parser.add_argument("--bench", action="store_true",
                        help="벤치마크 모드: 결과를 bench/results/에 CSV로 저장")
    parser.add_argument("--stages", type=parse_stages, default=None,
                        help="벤치마크 단계(적 수), 예: 100,500,1000. 기본은 5단계 전체")
    parser.add_argument("--profile", action="store_true",
                        help="벤치마크와 함께 cProfile 결과(.prof)를 저장")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)

    if args.bench:
        import config
        from bench.benchmark import run_benchmark

        run_benchmark(version=args.version,
                      seed=config.BENCH_SEED if args.seed is None else args.seed,
                      stages=args.stages or config.BENCH_STAGES,
                      profile=args.profile)
        return

    from core.game import Game  # pygame 초기화는 인자 확인 뒤에

    Game(version=args.version, seed=args.seed, dev=args.dev).run()


if __name__ == "__main__":
    main()
