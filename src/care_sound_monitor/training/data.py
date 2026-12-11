"""Data access for training."""

from __future__ import annotations

import keras

from care_sound_monitor.preprocessing import LogMelBatchGenerator


class KerasBatches(keras.utils.PyDataset):
    """Adapter: :class:`LogMelBatchGenerator` -> Keras. ``model.fit`` does not accept the generator."""

    def __init__(self, generator: LogMelBatchGenerator) -> None:
        super().__init__()
        self.generator = generator

    def __len__(self) -> int:
        return len(self.generator)

    def __getitem__(self, i: int):
        return self.generator[i]

    def on_epoch_end(self) -> None:
        self.generator.on_epoch_end()
