# test_sim.py
# Minimal test script to attach a robot and an extra free-floating object

from dm_control import mjcf
import mujoco
import mujoco.viewer


def build_scene(robot_xml: str, object_xml: str) -> mjcf.RootElement:
    arena = mjcf.RootElement()

    # Load and attach robot
    robot = mjcf.from_path(robot_xml)
    arena.worldbody.attach(robot)

    # Load and attach free object
    obj = mjcf.from_path(object_xml)
    # Merge mesh assets
    for asset in obj.asset.all_children():
        if asset.tag == 'mesh':
            arena.asset.append(asset)
    # Attach object under top-level worldbody
    arena.worldbody.attach(obj)

    return arena


def main():
    # Hardcoded paths for robot and object XML
    robot_xml = "/home/krw517/krw_project/gello_software/third_party/mujoco_menagerie/ufactory_xarm7/scene.xml"
    object_xml = "/home/krw517/krw_project/gello_software/third_party/mujoco_menagerie/ufactory_xarm7/obj_box_06.xml"

    arena = build_scene(robot_xml, object_xml)

    # Collect mesh assets
    assets = {
        a.file.get_vfs_filename(): a.file.contents
        for a in arena.asset.all_children() if a.tag == 'mesh'
    }

    xml_string = arena.to_xml_string()
    model = mujoco.MjModel.from_xml_string(xml_string, assets)
    data = mujoco.MjData(model)

    # Print summary
    print(f"Model loaded. njnt={model.njnt}, nv={model.nv}")
    print("Bodies in worldbody:")
    for body in arena.worldbody.find_all('body'):
        print(" -", body.name)

    # Launch viewer
    viewer = mujoco.viewer.launch_passive(model, data)
    viewer.run()


if __name__ == "__main__":
    main()