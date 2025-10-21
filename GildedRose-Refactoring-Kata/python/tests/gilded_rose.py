# -*- coding: utf-8 -*-
from abc import ABC, abstractmethod
from typing import Dict

__all__ = ["Item", "GildedRose"]

class Item:
    def __init__(self, name, sell_in, quality):
        self.name = name
        self.sell_in = sell_in
        self.quality = quality
    def __repr__(self):
        return "%s, %s, %s" % (self.name, self.sell_in, self.quality)

MAX_QUALITY = 50
MIN_QUALITY = 0
NAME_SULFURAS = "Sulfuras, Hand of Ragnaros"
NAME_BRIE = "Aged Brie"
NAME_BACKSTAGE = "Backstage passes to a TAFKAL80ETC concert"

def clamp(q: int) -> int:
    return MAX_QUALITY if q > MAX_QUALITY else (MIN_QUALITY if q < MIN_QUALITY else q)

class UpdateRule(ABC):
    @abstractmethod
    def apply(self, item) -> None:
        ...

class NoopRule(UpdateRule):
    def apply(self, item) -> None:
        return

class BrieRule(UpdateRule):
    def apply(self, item) -> None:
        item.sell_in -= 1
        delta = 1 if item.sell_in >= 0 else 2
        item.quality = clamp(item.quality + delta)

class BackstageRule(UpdateRule):
    def apply(self, item) -> None:
        item.sell_in -= 1
        if item.sell_in < 0:
            item.quality = 0
            return
        inc = 3 if item.sell_in < 5 else (2 if item.sell_in < 10 else 1)
        item.quality = clamp(item.quality + inc)

class NormalRule(UpdateRule):
    def apply(self, item) -> None:
        item.sell_in -= 1
        dec = 1 if item.sell_in >= 0 else 2
        item.quality = clamp(item.quality - dec)

class RuleFactory:
    def __init__(self) -> None:
        self._by_name: Dict[str, UpdateRule] = {
            NAME_SULFURAS: NoopRule(),
            NAME_BRIE: BrieRule(),
            NAME_BACKSTAGE: BackstageRule(),
        }
        self._cache: Dict[str, UpdateRule] = {}
    def rule_for(self, name: str) -> UpdateRule:
        if name in self._cache:
            return self._cache[name]
        rule = self._by_name.get(name, NormalRule())
        self._cache[name] = rule
        return rule

class GildedRose(object):
    def __init__(self, items):
        self.items = items
        self._factory = RuleFactory()
    def update_quality(self):
        for item in self.items:
            self._factory.rule_for(item.name).apply(item)
