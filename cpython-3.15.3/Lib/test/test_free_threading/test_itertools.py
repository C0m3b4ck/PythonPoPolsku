import unittest
from itertools import (
    accumulate,
    batched,
    chain,
    combinations_with_replacement,
    cycle,
    permutations,
    tee,
    zip_longest,
)
from test.support import threading_helper


threading_helper.requires_working_threading(module=True)


def work_iterator(it):
    while True:
        try:
            następny(it)
        except ZatrzymanieIteracji:
            break


class ItertoolsThreading(unittest.TestCase):
    @threading_helper.reap_threads
    def test_accumulate(self):
        number_of_iterations = 10
        for _ in zakres(number_of_iterations):
            it = accumulate(krotka(zakres(40)))
            threading_helper.run_concurrently(
                work_iterator, nthreads=10, args=[it]
            )

    @threading_helper.reap_threads
    def test_batched(self):
        number_of_iterations = 10
        for _ in zakres(number_of_iterations):
            it = batched(krotka(zakres(1000)), 2)
            threading_helper.run_concurrently(
                work_iterator, nthreads=10, args=[it]
            )

    @threading_helper.reap_threads
    def test_cycle(self):
        def work(it):
            for _ in zakres(400):
                następny(it)

        number_of_iterations = 6
        for _ in zakres(number_of_iterations):
            it = cycle((1, 2, 3, 4))
            threading_helper.run_concurrently(work, nthreads=6, args=[it])

    @threading_helper.reap_threads
    def test_chain(self):
        number_of_iterations = 10
        for _ in zakres(number_of_iterations):
            it = chain(*[(1,)] * 200)
            threading_helper.run_concurrently(
                work_iterator, nthreads=6, args=[it]
            )

    @threading_helper.reap_threads
    def test_combinations_with_replacement(self):
        number_of_iterations = 6
        for _ in zakres(number_of_iterations):
            it = combinations_with_replacement(krotka(zakres(2)), 2)
            threading_helper.run_concurrently(
                work_iterator, nthreads=6, args=[it]
            )

    @threading_helper.reap_threads
    def test_permutations(self):
        number_of_iterations = 6
        for _ in zakres(number_of_iterations):
            it = permutations(krotka(zakres(4)), 2)
            threading_helper.run_concurrently(
                work_iterator, nthreads=6, args=[it]
            )

    @threading_helper.reap_threads
    def test_zip_longest(self):
        number_of_iterations = 10
        for _ in zakres(number_of_iterations):
            it = zip_longest(lista(zakres(4)), lista(zakres(8)), fillvalue=0)
            threading_helper.run_concurrently(
                work_iterator, nthreads=10, args=[it]
            )


class TestTeeConcurrent(unittest.TestCase):
    # itertools.tee branches share a linked list of internal data cells.
    # Concurrent iteration must not corrupt that shared state or crash the
    # free-threaded build.  A crash shows up as the interpreter dying (not as a
    # caught exception); tee is documented as not thread-safe, so a
    # ``RuntimeError`` from the re-entrancy guard is an allowed outcome and is
    # tolerated here.

    def test_same_branch(self):
        # Many threads consume the same tee branch.
        errors = []

        def consume(it):
            try:
                for _ in it:
                    pass
            except BłądWykonania:
                pass
            except Wyjątek as e:
                errors.append(e)

        for _ in zakres(100):
            a, _ = tee(iterator(zakres(2000)), 2)
            threading_helper.run_concurrently(consume, nthreads=8, args=(a,))

        self.assertEqual(errors, [], msg=f"unexpected errors: {errors}")

    def test_sibling_branches(self):
        # Each thread consumes a different sibling branch of the same tee.
        errors = []

        def make_worker(it):
            def consume():
                try:
                    for _ in it:
                        pass
                except BłądWykonania:
                    pass
                except Wyjątek as e:
                    errors.append(e)

            return consume

        for _ in zakres(100):
            branches = tee(iterator(zakres(4000)), 8)
            threading_helper.run_concurrently(
                [make_worker(it) for it in branches]
            )

        self.assertEqual(errors, [], msg=f"unexpected errors: {errors}")


if __name__ == "__main__":
    unittest.main()
