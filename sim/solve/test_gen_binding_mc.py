"""Drift check: the committed sim/solve/mc/requests-sized/, sim/solve/mc/requests-topup/ and
sim/solve/mc/requests/ sets must equal what `gen_binding_mc.py` generates (byte-for-byte; no missing,
extra or altered files). Recorded yield results cite these request files as inputs (issue #71); the
binding set is checked since issue #183, the funded ss/sf top-up set since issue #31's 2026-12-06
ruling. Generates into a temp dir; never touches the working tree.
Run: python3 -I sim/solve/test_gen_binding_mc.py"""
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_binding_mc as G  # noqa: E402

COMMITTED = os.path.join(HERE, "mc", "requests-sized")
COMMITTED_BINDING = os.path.join(HERE, "mc", "requests")
COMMITTED_TOPUP = os.path.join(HERE, "mc", "requests-topup")


def read_dir(d):
    out = {}
    for n in sorted(os.listdir(d)):
        with open(os.path.join(d, n), "rb") as f:
            out[n] = f.read()
    return out


def diff(committed, fresh):
    """Human-readable list of drift between two {name: bytes} maps; empty if identical."""
    msgs = ["missing from committed set: " + n for n in sorted(fresh.keys() - committed.keys())]
    msgs += ["extra in committed set: " + n for n in sorted(committed.keys() - fresh.keys())]
    msgs += ["content differs: " + n for n in sorted(committed.keys() & fresh.keys()) if committed[n] != fresh[n]]
    return msgs


class RequestsDriftMixin:
    """The six drift checks shared by every committed request set. A concrete class
    subclasses this plus unittest.TestCase and supplies: tmp_prefix, generate (a
    callable writing the fresh set into a directory), committed_dir, the
    sample_count / sample_count_perturbed bytes for the altered-file control,
    extra_name, and regen_command."""

    tmp_prefix = None
    generate = None
    committed_dir = None
    sample_count = None
    sample_count_perturbed = None
    extra_name = None
    regen_command = None

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix=cls.tmp_prefix)
        cls.fresh_dir = os.path.join(cls.tmp, "fresh")
        cls.generate(cls.fresh_dir)
        cls.fresh = read_dir(cls.fresh_dir)
        cls.committed = read_dir(cls.committed_dir)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_committed_matches_generator(self):
        self.assertEqual(diff(self.committed, self.fresh), [], "regenerate with: " + self.regen_command)

    def test_nonempty(self):
        self.assertGreater(len(self.fresh), 0)

    # --- negative controls: perturbed copies must be detected ---
    def test_detects_altered_file(self):
        c = dict(self.committed)
        k = sorted(c)[0]
        c[k] = c[k].replace(self.sample_count, self.sample_count_perturbed, 1)
        self.assertNotEqual(c[k], self.committed[k])
        self.assertEqual(diff(c, self.fresh), ["content differs: " + k])

    def test_detects_missing_file(self):
        c = dict(self.committed)
        k = sorted(c)[0]
        del c[k]
        self.assertEqual(diff(c, self.fresh), ["missing from committed set: " + k])

    def test_detects_extra_file(self):
        c = dict(self.committed)
        c[self.extra_name] = b"{}\n"
        self.assertEqual(diff(c, self.fresh), ["extra in committed set: " + self.extra_name])

    def test_detects_trailing_newline_difference(self):
        c = dict(self.committed)
        k = sorted(c)[0]
        c[k] = c[k].rstrip(b"\n")
        self.assertEqual(diff(c, self.fresh), ["content differs: " + k])


class SizedRequestsDrift(RequestsDriftMixin, unittest.TestCase):
    tmp_prefix = "sized-gen-"
    generate = staticmethod(lambda d: G.write_requests(G.sized_requests(), d))
    committed_dir = COMMITTED
    sample_count = b'"n": 50'
    sample_count_perturbed = b'"n": 51'
    extra_name = "mc_sized_extra.json"
    regen_command = "python3 -I sim/solve/gen_binding_mc.py --sized"


class BindingRequestsDrift(RequestsDriftMixin, unittest.TestCase):
    tmp_prefix = "binding-gen-"
    generate = staticmethod(lambda d: G.write_requests(G.all_requests(), d))
    committed_dir = COMMITTED_BINDING
    sample_count = b'"n": 30'
    sample_count_perturbed = b'"n": 31'
    extra_name = "mc_bind_extra.json"
    regen_command = "python3 -I sim/solve/gen_binding_mc.py"


class TopupRequestsDrift(RequestsDriftMixin, unittest.TestCase):
    tmp_prefix = "topup-gen-"
    generate = staticmethod(lambda d: G.write_requests(G.topup_requests(), d))
    committed_dir = COMMITTED_TOPUP
    sample_count = b'"n": 50'
    sample_count_perturbed = b'"n": 51'
    extra_name = "mc_topup_extra.json"
    regen_command = "python3 -I sim/solve/gen_binding_mc.py --topup"

    @staticmethod
    def _seeds(files):
        return [json.loads(b)["monte_carlo"]["seed"] for b in files.values()]

    def test_covers_the_two_funded_cells_only_all_five_oscillators(self):
        cells = {(n.split("_")[4], n.split("_")[5], n.split("_")[6]) for n in self.fresh}
        oscs = {n.split("_")[3] for n in self.fresh}
        chunks = {n.split("_")[7] for n in self.fresh}
        self.assertEqual(cells, {("ss", "1.98V", "27C"), ("sf", "1.98V", "27C")})
        self.assertEqual(oscs, {"hd", "nmos", "pmos", "subth", "wire"})
        self.assertEqual(chunks, {"c%d.json" % k for k in range(4)})
        self.assertEqual(len(self.fresh), 40)

    def test_seeds_are_fresh_against_every_earlier_campaign(self):
        earlier = set(self._seeds(read_dir(COMMITTED))) | set(self._seeds(read_dir(COMMITTED_BINDING)))
        seeds = self._seeds(self.fresh)
        self.assertEqual(len(set(seeds)), 4)   # one seed per chunk, shared by that chunk's 10 requests
        self.assertFalse(set(seeds) & earlier)

    def test_each_request_is_the_sized_request_under_a_fresh_seed(self):
        sized = read_dir(COMMITTED)
        fresh_seeds = set(self._seeds(self.fresh))
        for name, raw in self.fresh.items():
            sized_name = name.replace("mc_topup_", "mc_sized_")
            got, want = json.loads(raw), json.loads(sized[sized_name])
            self.assertIn(got["monte_carlo"].pop("seed"), fresh_seeds)
            want["monte_carlo"].pop("seed")
            self.assertEqual(got, want, sized_name)


if __name__ == "__main__":
    unittest.main()
