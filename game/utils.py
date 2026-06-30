#=== 工具函数：获取文明类型 ===
#用来映射函数，后面（怪物强度、地图风格、回响文本）可以复用
#整个项目的核心路由器？
def get_civilization(floor):
    if floor <= 2:
        return "speaker"
    elif floor <= 5:
        return "builder"
    elif floor <= 7:
        return "forgetter"
    else:
        return "listener"