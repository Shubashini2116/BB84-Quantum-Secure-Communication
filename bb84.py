"""BB84 QKD with eavesdropper detection for disaster-response messages (Qiskit simulation)."""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler

rng = np.random.default_rng(42)
sampler = StatevectorSampler(seed=42)
THRESHOLD = 0.11  # abort if QBER is above 11%


def prepare(bit, basis):
    qc = QuantumCircuit(1)
    if bit:
        qc.x(0)
    if basis:          # 1 = X basis
        qc.h(0)
    return qc


def measure(circuits, bases):
    """One qubit, one shot each."""
    jobs = []
    for qc, basis in zip(circuits, bases):
        m = qc.copy()
        if basis:
            m.h(0)
        m.measure_all()
        jobs.append(m)
    result = sampler.run(jobs, shots=1).result()
    return np.array([int(r.data.meas.get_bitstrings()[0]) for r in result])


def run(n=1024, p_eve=0.0):
    a_bits, a_bases, b_bases, e_bases = (rng.integers(0, 2, n) for _ in range(4))
    channel = [prepare(b, s) for b, s in zip(a_bits, a_bases)]
    hit = np.flatnonzero(rng.random(n) < p_eve)   # qubits Eve intercepts
    if len(hit):
        e_bits = measure([channel[i] for i in hit], e_bases[hit])
        for i, bit in zip(hit, e_bits):
            channel[i] = prepare(bit, e_bases[i])
    b_bits = measure(channel, b_bases)
    same = a_bases == b_bases                      # basis sifting
    a_key, b_key = a_bits[same], b_bits[same]
    check = np.zeros(len(a_key), bool)             # public sample, then discarded
    check[rng.choice(len(a_key), len(a_key) // 4, replace=False)] = True
    qber = np.mean(a_key[check] != b_key[check])
    return qber, a_key[~check], b_key[~check]


def xor(data, bits):
    pad = np.packbits(bits[: len(data) * 8]).tobytes()
    return bytes(d ^ k for d, k in zip(data, pad))


if __name__ == "__main__":
    message = b"Camp 3: 4 need medicine"
    for p in (0.0, 0.25, 0.5, 0.75, 1.0):
        qber, a_key, b_key = run(p_eve=p)
        status = "ABORT" if qber > THRESHOLD else "SAFE"
        print(f"Eve intercepts {p:>4.0%} | QBER {qber:6.1%} | key bits {len(a_key)} | {status}")
        if p == 0:
            cipher = xor(message, a_key)
            print("  encrypted:", cipher.hex())
            print("  decrypted:", xor(cipher, b_key).decode())
