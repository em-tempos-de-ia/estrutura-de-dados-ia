"""O cProfile mede tempo decorrido (relógio de parede), e não só tempo de CPU.

Uma função espera 0,3 s em time.sleep e outra faz uma conta. Com o relógio
padrão, a espera aparece no relatório; com time.process_time, quase some.
"""
import cProfile
import pstats
import time

def espera():
    time.sleep(0.3)

def calcula():
    s = 0
    for i in range(2_000_000):
        s += i

def main():
    espera()
    calcula()

for rotulo, relogio in (("relógio padrão", None), ("time.process_time", time.process_time)):
    perfil = cProfile.Profile(relogio) if relogio else cProfile.Profile()
    perfil.runcall(main)
    st = pstats.Stats(perfil).stats
    cum = {f[2]: v[3] for f, v in st.items()}
    print(f"{rotulo:18s} espera: {cum['espera']:.3f} s   calcula: {cum['calcula']:.3f} s")
