"""The pharmacy maths: mean kinetic temperature (MKT) and Arrhenius ageing."""
import numpy as np

R = 8.314462          # J / (mol K)
EA_DEFAULT = 83.144   # kJ/mol, the customary value for MKT


def mkt(temps_c, ea_kj=EA_DEFAULT):
    """Haynes equation, for equally spaced readings in deg C."""
    t = np.asarray(temps_c, dtype=float) + 273.15
    a = ea_kj * 1000 / R
    return a / -np.log(np.mean(np.exp(-a / t))) - 273.15


def ageing_factor(temps_c, label_c, ea_kj=EA_DEFAULT):
    """Average degradation rate compared with sitting at exactly label_c."""
    t = np.asarray(temps_c, dtype=float) + 273.15
    a = ea_kj * 1000 / R
    return float(np.mean(np.exp(-a * (1 / t - 1 / (label_c + 273.15)))))
