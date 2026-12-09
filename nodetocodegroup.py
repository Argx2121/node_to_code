import bpy


float_min_max = {-3.4028234663852886e+38, 3.4028234663852886e+38}


def get_node_groups():
    def write_line(string):
        text_file.write(string + "\n")

    bpy.ops.text.new()
    text_file = bpy.data.texts[-1]
    text_file.name = "Node Groups"

    if not bpy.context.selected_objects or bpy.context.selected_objects[0].type != "MESH":
        text_file.write("No Mesh Selected")
        return

    # get list of all nodes that are selected
    selected_nodes = [a for a in bpy.context.selected_objects[0].material_slots[0].material.node_tree.nodes if a.select]
    # limit list to only node groups
    node_groups = [a for a in selected_nodes if a.type == "GROUP"]

    if not node_groups:
        text_file.write("No Node Groups selected")
        return

    write_line(str(len(node_groups)) + " Node Group(s) selected")
    text_file.write("\n")

    for group in node_groups:
        write_line(group.node_tree.name)
    write_line("-"*20)

    bad_props = {"identifier", "is_output", "bl_socket_idname", "attribute_domain"}
    good_props = {"default_value", "hide_value", "min_value", "max_value", "hide_value", "subtype"}

    for group in node_groups:
        group_name = group.node_tree.name

        bpy.ops.text.new()
        text_file = bpy.data.texts[-1]
        text_file.name = group_name

        write_line(f"tree = bpy.data.node_groups.new('{group_name}', 'ShaderNodeTree')")
        write_line(f"tree.use_fake_user = {group.node_tree.use_fake_user}")

        write_line("")
        write_line("# Group inputs")
        for g_node in group.node_tree.interface.items_tree:
            g_node: bpy.types.NodeSocket
            if g_node.in_out == "OUTPUT":
                continue
            write_line(f"var = tree.interface.new_socket(name='{g_node.name}', description='{g_node.description}', in_out='INPUT', socket_type='{g_node.bl_socket_idname}')")
            g_node_props = [attribute for attribute in g_node.bl_rna.properties.keys() if attribute not in
                            bpy.types.Node.bl_rna.properties.keys()]
            g_node_props = set(g_node_props) - bad_props

            for n_prop in g_node_props:
                prop = getattr(g_node, n_prop)
                if str(n_prop) not in good_props:
                    continue
                if str(n_prop) == "default_value":
                    bruh_prop = prop
                    if g_node.socket_type in {"NodeSocketColor", "NodeSocketVector"}:
                        bruh_prop = prop[::]
                    write_line(f"var.{n_prop} = {bruh_prop}")
                elif str(n_prop) == 'subtype':
                    if prop != "NONE":
                        write_line(f"var.{n_prop} = '{prop}'")
                else:
                    write_line(f"var.{n_prop} = {prop}")
            write_line("")

        write_line("# Group outputs")
        for g_node in group.node_tree.interface.items_tree:
            g_node: bpy.types.NodeSocket
            if g_node.in_out == "INPUT":
                continue
            write_line(f"var = tree.interface.new_socket(name='{g_node.name}',  in_out='OUTPUT', socket_type='{g_node.bl_socket_idname}')")
            g_node_props = [attribute for attribute in g_node.bl_rna.properties.keys() if attribute not in
                            bpy.types.Node.bl_rna.properties.keys()]
            g_node_props = set(g_node_props) - bad_props

            for n_prop in g_node_props:
                prop = getattr(g_node, n_prop)
                if str(n_prop) not in good_props:
                    continue
                if str(n_prop) == "default_value":
                    bruh_prop = prop
                    if g_node.socket_type in {"NodeSocketColor", "NodeSocketVector"}:
                        bruh_prop = prop[::]
                    write_line(f"var.{n_prop} = {bruh_prop}")
                elif str(n_prop) == 'subtype':
                    if prop != "NONE":
                        write_line(f"var.{n_prop} = '{prop}'")
                else:
                    write_line(f"var.{n_prop} = {prop}")
            write_line("")

        write_line("# Group Nodes")
        for g_node in group.node_tree.nodes:
            g_node: bpy.types.Node
            write_line(f"var = tree.nodes.new(type='{g_node.bl_idname}')")
            write_line(f"var.name = '{g_node.name}'")
            if g_node.label:
                write_line(f"var.label = '{g_node.label}'")
            if g_node.width != 140.0:
                write_line("var.width = " + str(g_node.width))
            if g_node.height != 100.0:
                write_line("var.height = " + str(g_node.height))
            write_line("var.location = " + str(g_node.location[:]))
            if g_node.mute:
                write_line("var.mute = " + str(g_node.mute))
            if g_node.hide:
                write_line("var.hide = " + str(g_node.hide))
            if g_node.use_custom_color:
                write_line("var.use_custom_color = " + str(g_node.use_custom_color))
                write_line("var.color = " + str(g_node.color[:]))

            for i, n_input in enumerate(g_node.inputs):
                if "NodeSocketFloat" in n_input.bl_idname or "NodeSocketInt" in n_input.bl_idname:
                    write_line(f"var.inputs[{i}].default_value = {n_input.default_value}")
                elif n_input.bl_idname in ["NodeSocketColor"] or "NodeSocketVector" in n_input.bl_idname:
                    write_line(f"var.inputs[{i}].default_value = {n_input.default_value[:]}")

            for i, n_input in enumerate(g_node.outputs):
                if "NodeSocketFloat" in n_input.bl_idname or "NodeSocketInt" in n_input.bl_idname:
                    write_line(f"var.outputs[{i}].default_value = {n_input.default_value}")
                elif n_input.bl_idname in ["NodeSocketColor"] or "NodeSocketVector" in n_input.bl_idname:
                    write_line(f"var.outputs[{i}].default_value = {n_input.default_value[:]}")

            g_node_props = [attribute for attribute in g_node.bl_rna.properties.keys() if attribute not in
                            bpy.types.Node.bl_rna.properties.keys()]
            g_node_props = set(g_node_props) - bad_props
            for n_prop in g_node_props:
                prop = getattr(g_node, n_prop)
                if str(n_prop) in {"min_value", "max_value"} and prop in float_min_max:
                    continue
                if type(prop) in {bool, list, int, float, tuple}:
                    write_line(f"var.{n_prop} = {prop}")
                elif type(prop) == str and prop:
                    write_line(f"var.{n_prop} = '{prop}'")

            if g_node.bl_idname == "ShaderNodeRGBCurve":
                for i, curve in enumerate(g_node.mapping.curves):
                    loc = 0
                    for point in curve.points:
                        if point.location[:] == loc:
                            continue  # ??
                        write_line(f"curve = var.mapping.curves[{i}].points.new{point.location[:]}")
                        write_line(f"curve.handle_type = '{point.handle_type}'")
                        loc = point.location[:]
            write_line("")

        write_line("# Group Node links")
        for link in group.node_tree.links:
            from_l = repr(link.from_socket).replace(repr(group.node_tree), "tree")
            to_l = repr(link.to_socket).replace(repr(group.node_tree), "tree")
            write_line(f"tree.links.new({from_l}, {to_l})")
        # group inputs / outputs can have the same name, but nodes all have different names


if __name__ == "__main__":
    get_node_groups()