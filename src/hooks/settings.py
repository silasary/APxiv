from settings import Bool, Group


from typing import Union


class XivSettings(Group):
    """host.yaml settings for advanced options."""

    class AllowBigFish(Bool):
        """Allow Big Fish to be added to the location pool for fishsanity"""

    #class AllowEvergreen(Bool):
    #    """Allow Evergreen high end content such as Ultimates to be added to the location pool. (Currently unused)"""

    allow_big_fish: Union[AllowBigFish, bool] = False
    #allow_evergreen: Union[AllowEvergreen, bool] = False
