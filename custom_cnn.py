# 兼容桥接：旧模型 pickle 引用 "custom_cnn"，实际代码已迁移到 env.cnn
from env.cnn import SmallGridCNN  # noqa: F401
