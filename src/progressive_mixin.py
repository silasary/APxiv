try:
    from worlds.AutoWorld import ProgressiveItemsMixin
except ImportError:
    # Vendored from https://github.com/ArchipelagoMW/Archipelago/pull/6145
    from collections.abc import Mapping
    from typing import Any

    from BaseClasses import CollectionState, Item

    class ProgressiveItemsMixin:
        progressive_chains: dict[str, tuple[str]] = {}
        """Progressive item chains that will be collected in order"""

        def collect(self, state: "CollectionState", item: "Item") -> bool:
            if super().collect(state, item): # type: ignore
                if item.name in self.progressive_chains:
                    progressive_chain = self.progressive_chains[item.name]
                    collected_index = state.count(item.name, self.player) - 1
                    if collected_index < len(progressive_chain):
                        state.add_item(progressive_chain[collected_index], self.player)

                return True

            return False

        def remove(self, state: "CollectionState", item: "Item") -> bool:
            if super().remove(state, item): # type: ignore
                if item.name in self.progressive_chains:
                    progressive_chain = self.progressive_chains[item.name]
                    removed_index = state.count(item.name, self.player)
                    if removed_index < len(progressive_chain):
                        state.remove_item(progressive_chain[removed_index], self.player)

                return True

            return False

        def fill_slot_data(self) -> Mapping[str, Any]:
            slot_data = super().fill_slot_data() # type: ignore

            slot_data["progressive_chains"] = self.progressive_chains;

            return slot_data

__all__ = ["ProgressiveItemsMixin"]
