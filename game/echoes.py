#Echo实体结构+Echo文本数据库
#先做占位文本出现，保证系统跑通
class EchoFragment:
    """
    地图上的一个回响碎片
    """
    def __init__(
        self,
        echo_id,
        pos,
        memory,
        tier,
        civilization,
        floor_found
    ):

        self.echo_id = echo_id
        self.pos = pos
        self.memory = memory
        self.tier = tier
        self.civilization = civilization
        self.floor_found = floor_found
        
    def to_dict(self):
        return {
            "echo_id":self.echo_id,
            "pos": self.pos,
            "memory": self.memory,
            "tier": self.tier,
            "civilization": self.civilization,
            "floor_found": self.floor_found
        }