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
        
ECHO_FRAGMENTS = {
    "speaker": {
        "civilization": [
            "这里曾经住着相信语言的人。",
            "墙上刻满了名字，没有一个能再被认出。"
        ],

        "individual": [
            "她说她记不住我的脸了，没关系，我记得。",
            "我把名字念了一千遍，后来连名字也认不出自己了。"
        ]
    },

    "builder": {
        "civilization": [
            "语言会消失，但石头不会。"
        ],

        "individual": [
            "我建的那道墙，本来是想挡住风的。"
        ]
    },

    "forgetter": {
        "civilization": [
            "也许执着本身才是问题。"
        ],

        "individual": [
            "我试着不再记得。"
        ]
    },

    "listener": {
        "civilization": [
            "又有人来了。"
        ],

        "individual": [
            "你找到了吗。"
        ]
    }
}