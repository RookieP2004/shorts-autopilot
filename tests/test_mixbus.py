import numpy as np
from autopilot import audio, mixbus, voicecheck

SR = audio.SR


def test_master_is_stereo_voice_centred_and_under_ceiling():
    n = SR * 4
    t = np.arange(n) / SR
    vo = (0.3 * np.sin(2 * np.pi * 220 * t) * (t > 1)).astype(np.float32)
    mus = np.stack([0.2 * np.sin(2 * np.pi * 110 * t), 0.2 * np.sin(2 * np.pi * 131 * t)], 1).astype(np.float32)
    fx = [dict(x=audio.sfx("rain")[:SR], at=0.2, nm="rain", prio=1), dict(x=audio.sfx("tick"), at=2.0, nm="tick", prio=1)]
    out, stems = mixbus.master(vo, fx, mus, np.ones(n, np.float32), lufs=-14, log=lambda *a: None)
    assert out.shape == (n, 2)
    assert np.abs(out).max() <= 10 ** (-2.0 / 20) + 1e-3                      # the ceiling holds
    v = stems["voice"]
    assert np.allclose(v[:, 0], v[:, 1])                                        # Ved dead centre
    assert np.abs(out[:, 0] - out[:, 1]).max() > 1e-3                           # but the mix is really stereo


def test_music_ducks_its_centre_more_than_its_sides():
    n = SR * 2
    rng = np.random.default_rng(1)
    m = rng.standard_normal((n, 2)).astype(np.float32) * .1
    d = mixbus.duck_music(m, np.ones(n, np.float32))
    mid = lambda x: np.mean(((x[:, 0] + x[:, 1]) / 2) ** 2)
    side = lambda x: np.mean(((x[:, 0] - x[:, 1]) / 2) ** 2)
    assert mid(d) / mid(m) < side(d) / side(m)


def test_peak_time_hears_the_first_strong_transient():
    x = np.zeros(int(.3 * SR), np.float32)
    x[int(.02 * SR)] = .9; x[int(.12 * SR)] = 1.0                               # click ... clack (a bit louder)
    assert abs(audio.peak_time(x) - .02) < .012


def test_bed_shape_trims_and_fades():
    y = audio.bed_shape(np.ones(SR * 3, np.float32), dur=1.0)
    assert len(y) == SR and y[0] == 0 and y[-1] == 0


def test_homophones_count_as_heard():
    acc, miss = voicecheck.score("It threw billions of tonnes", "It through billions of tons")
    assert acc == 1.0 and not miss


def test_new_ambience_names_are_valid():
    from autopilot.spec import SFX
    for n in ("crackle", "rain", "spark", "crowd", "wind", "sizzle", "telegraph"):
        assert n in SFX and audio.lib_takes(n), n
