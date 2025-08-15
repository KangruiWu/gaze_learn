


from dm_control import mjcf
from mujoco import MjModel, MjData
from gello.robots.sim_robot import build_scene

# 构建 arena 并拿到 XML
arena = build_scene("experiments/scenes/table_with_tangram_xarm7.xml")
xml = arena.to_xml_string()
with open("arena_test.xml", "w") as f:
    f.write(xml)

# 收集 mesh 资源 —— 注意这里用 find_all
assets = {}
for mesh in arena.asset.find_all("mesh"):
    vfs_name = mesh.file.get_vfs_filename()
    assets[vfs_name] = mesh.file.contents
    print("Registered mesh:", vfs_name)

# 用内存 assets 加载模型
model = MjModel.from_xml_string(xml, assets)
data  = MjData(model)
print("Loaded OK, nu =", model.nu)
