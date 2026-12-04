"""Substituto do torchmcubes (que pede compilação) pelo PyMCubes, só para este teste em CPU."""
import mcubes
import numpy as np
import torch


def marching_cubes(volume: torch.Tensor, nivel: float):
    v, f = mcubes.marching_cubes(volume.numpy(), nivel)
    return torch.from_numpy(v[:, ::-1].astype(np.float32).copy()), torch.from_numpy(f.astype(np.int64))
