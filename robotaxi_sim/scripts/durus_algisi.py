"""Estimate transverse paint distance from the calibrated simulation camera."""
import math

import numpy as np


class StopLineDetector:
    def __init__(self, width, height):
        self.spacing = 0.04
        self.forward = np.arange(1.7, 9.02, self.spacing)
        lateral = np.linspace(-0.75, 0.75, 21)
        focal = width / (2 * math.tan(1.65 / 2))
        ahead = self.forward - 0.798573
        depth = ahead * math.cos(0.24) + 1.10 * math.sin(0.24)
        vertical = (1.10 * math.cos(0.24) - ahead * math.sin(0.24)) / depth
        rows = np.rint((height-1)/2 + focal*vertical).astype(int)
        cols = np.rint((width-1)/2 - focal*lateral[None, :]/depth[:, None]).astype(int)
        self.visible = (rows >= 0) & (rows < height)
        self.rows = rows.clip(0, height-1)
        self.cols = cols.clip(0, width-1)

    def distance(self, gray):
        pixels = gray[self.rows[:, None], self.cols]
        hits = []
        for column, strip in enumerate(pixels.T):
            bright = (strip > 130) & self.visible
            changes = np.diff(bright.astype(int), prepend=0, append=0)
            for start, end in zip(np.flatnonzero(changes == 1), np.flatnonzero(changes == -1)):
                if start < 3 or end+3 >= len(strip) or not self.visible[start-3]:
                    continue
                if not 0.12 <= (end-start)*self.spacing <= 0.65:
                    continue
                if strip[start-3:start].min() < 100 and strip[end:end+3].min() < 100:
                    hits.append((column, self.forward[start]))
        if hits:
            columns, distances = np.array(hits).T
            for candidate in sorted(distances):
                near = abs(distances-candidate) < 0.18
                if len(np.unique(columns[near])) >= 16:
                    return float(np.median(distances[near]))
        return math.inf
