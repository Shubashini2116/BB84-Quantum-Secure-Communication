# Quantum-Secure Communication for Disaster Response (BB84)
Simulation of BB84 key distribution with an intercept-resend eavesdropper.

## Run
    pip install qiskit numpy
    python bb84.py

## Limitations
Ideal simulator only: no hardware noise, and the classical channel is assumed authenticated.
Light interception (25-50% of qubits here) can stay under the 11% threshold. Real systems add error correction and privacy amplification, which are not implemented.
