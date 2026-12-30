# SPDX-License-Identifier: GPL-3.0-or-later
"""Editable filament shaders for individual print material slots."""

import bpy

FINISHES = {
    "PLA": {"Roughness": 0.38, "IOR": 1.46, "Coat Weight": 0.08},
    "PETG": {"Roughness": 0.22, "IOR": 1.57, "Coat Weight": 0.32, "Coat Roughness": 0.14},
    "Silk": {"Roughness": 0.26, "Metallic": 0.42, "Anisotropic": 0.68,
             "Sheen Weight": 0.22, "Coat Weight": 0.18},
    "Matte": {"Roughness": 0.76, "Specular IOR Level": 0.28, "Diffuse Roughness": 0.4},
    "Translucent": {"Roughness": 0.17, "IOR": 1.48, "Transmission Weight": 0.82,
                    "Coat Weight": 0.12},
}


def filament_node(material):
    if material and material.node_tree:
        for node in material.node_tree.nodes:
            if (node.type == 'GROUP' and node.get("fdm_finish") and node.node_tree
                    and "Color" in node.inputs and "SSS" in node.inputs):
                return node


def silk_accent(node):
    if node.get("fdm_finish") != "Silk":
        return None
    if "Color 2" in node.inputs:
        return node.inputs["Color 2"]
    # Older Silk groups stored the second color inside the mix node.
    for mix in node.node_tree.nodes:
        if mix.type == 'MIX_RGB' and mix.label == "Filament to pink" and not mix.inputs[2].is_linked:
            return mix.inputs[2]


def make_material(finish, color, sss):
    name = f"FDMfier · {finish}"
    group = bpy.data.node_groups.new(name, 'ShaderNodeTree')
    material = bpy.data.materials.new(name)
    try:
        interface = group.interface
        tint = interface.new_socket(name="Color", in_out='INPUT', socket_type='NodeSocketColor')
        tint.default_value = color
        if finish == "Silk":
            second = interface.new_socket(name="Color 2", in_out='INPUT', socket_type='NodeSocketColor')
            second.default_value = (1.0, 0.012, 0.34, 1)
        amount = interface.new_socket(name="SSS", in_out='INPUT', socket_type='NodeSocketFloat')
        amount.subtype = 'FACTOR'
        amount.min_value, amount.max_value, amount.default_value = 0, 1, sss
        amount.description = "Subsurface scattering weight"
        interface.new_socket(name="Shader", in_out='OUTPUT', socket_type='NodeSocketShader')
        inputs = group.nodes.new("NodeGroupInput")
        inputs.location = (-740, 160) if finish == "Silk" else (-620, 180)
        bsdf = group.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.location = (0, 180)
        bsdf.label = finish + " finish"
        bsdf.width = 260
        for key, value in FINISHES[finish].items():
            bsdf.inputs[key].default_value = value
        bsdf.inputs["Subsurface Scale"].default_value = 0.5
        final_color = inputs.outputs["Color"]
        group.links.new(inputs.outputs["SSS"], bsdf.inputs["Subsurface Weight"])
        if finish == "Silk":
            # Continuous layer coordinates keep the gradient registered to variable heights.
            attribute = group.nodes.new("ShaderNodeAttribute")
            attribute.attribute_name = "fdm_layer_coordinate"
            attribute.location = (-1230, 520)
            phase = group.nodes.new("ShaderNodeMath")
            phase.operation = 'FRACT'
            phase.location = (-1000, 520)
            ramp = group.nodes.new("ShaderNodeValToRGB")
            ramp.location = (-780, 520)
            ramp.label = "Blend across each ridge"
            ramp.color_ramp.interpolation = 'EASE'
            ramp.color_ramp.elements[0].position = 0.12
            ramp.color_ramp.elements[1].position = 0.88
            mix = group.nodes.new("ShaderNodeMixRGB")
            mix.location = (-380, 540)
            mix.label = "Silk gradient"
            group.links.new(inputs.outputs["Color 2"], mix.inputs[2])
            group.links.new(attribute.outputs["Fac"], phase.inputs[0])
            group.links.new(phase.outputs[0], ramp.inputs["Fac"])
            group.links.new(ramp.outputs["Color"], mix.inputs[0])
            group.links.new(inputs.outputs["Color"], mix.inputs[1])
            final_color = mix.outputs[0]
            # Align anisotropic reflections with horizontal extrusion paths.
            geometry = group.nodes.new("ShaderNodeNewGeometry")
            geometry.location = (-740, -160)
            tangent = group.nodes.new("ShaderNodeVectorMath")
            tangent.operation = 'CROSS_PRODUCT'
            tangent.label = "Along the layer"
            tangent.location = (-380, -320)
            tangent.inputs[1].default_value = (0, 0, 1)
            group.links.new(geometry.outputs["Normal"], tangent.inputs[0])
            group.links.new(tangent.outputs[0], bsdf.inputs["Tangent"])
        group.links.new(final_color, bsdf.inputs["Base Color"])
        radius = group.nodes.new("ShaderNodeVectorMath")
        radius.operation = 'MULTIPLY_ADD'
        radius.label = "Color-dependent SSS radius"
        radius.width = 210
        radius.location = (-300, 140)
        radius.inputs[1].default_value = (0.6, 0.6, 0.6)
        radius.inputs[2].default_value = (0.4, 0.4, 0.4)
        group.links.new(final_color, radius.inputs[0])
        group.links.new(radius.outputs[0], bsdf.inputs["Subsurface Radius"])
        output = group.nodes.new("NodeGroupOutput")
        output.location = (380, 180)
        group.links.new(bsdf.outputs[0], output.inputs["Shader"])

        material.use_nodes = True
        material.diffuse_color = color
        tree = material.node_tree
        tree.nodes.clear()
        node = tree.nodes.new("ShaderNodeGroup")
        node.node_tree = group
        node["fdm_finish"] = finish
        node.width = 230
        node.location = (-300, 100)
        surface = tree.nodes.new("ShaderNodeOutputMaterial")
        surface.location = (60, 100)
        tree.links.new(node.outputs["Shader"], surface.inputs["Surface"])
        surface.select = False
        tree.nodes.active = node
        return material
    except Exception:
        bpy.data.materials.remove(material)
        bpy.data.node_groups.remove(group)
        raise


def show_material_colors(context):
    space = context.space_data
    if space and space.type == 'VIEW_3D' and space.shading.type == 'SOLID':
        space.shading.color_type = 'MATERIAL'


@bpy.app.handlers.persistent
def sync_filament_colors(scene, depsgraph):
    """Mirror shader edits into the viewport swatch, including older presets."""
    for update in depsgraph.updates:
        if not isinstance(update.id, bpy.types.Material):
            continue
        material = update.id.original
        if not material.is_editable:
            continue
        node = filament_node(material)
        if node:
            color = node.inputs["Color"].default_value[:]
            if material.diffuse_color[:] != color:
                material.diffuse_color = color


class FDM_OT_filament(bpy.types.Operator):
    bl_idname = "fdm_print.filament"
    bl_label = "Apply Filament"
    bl_description = "Create an editable filament for the selected preview slot"
    bl_options = {'REGISTER', 'UNDO'}
    finish: bpy.props.EnumProperty(items=[(name, name, "") for name in FINISHES])

    def execute(self, context):
        from . import active_source, existing_preview, JOB
        source = active_source(context)
        obj = existing_preview(context.scene, source) if source else None
        if not obj or JOB:
            return {'CANCELLED'}
        prior = obj.active_material
        node = filament_node(prior)
        color = prior.diffuse_color[:] if prior else (0.8, 0.8, 0.8, 1)
        sss = 0.35
        if node:
            color = node.inputs["Color"].default_value[:]
            sss = node.inputs["SSS"].default_value
        elif prior and prior.node_tree:
            shader = next((n for n in prior.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if shader:
                color = shader.inputs["Base Color"].default_value[:]
        material = make_material(self.finish, color, sss)
        if node and self.finish == "Silk":
            accent = silk_accent(node)
            if accent is not None:
                filament_node(material).inputs["Color 2"].default_value = accent.default_value[:]
        if obj.material_slots:
            obj.active_material = material
        else:
            obj.data.materials.append(material)
        show_material_colors(context)
        return {'FINISHED'}


def draw(layout, obj):
    header, body = layout.panel("FDM_FILAMENT", default_closed=False)
    header.label(text="Filament", icon='MATERIAL')
    if body is None:
        return
    if len(obj.material_slots) > 1:
        body.template_list("MATERIAL_UL_matslots", "fdm_slots", obj, "material_slots",
                           obj, "active_material_index", rows=min(4, len(obj.material_slots)))
        if obj.get("fdm_support_slot") and obj.active_material_index == obj.get("fdm_support_index", 1):
            body.label(text="Support material")
    node = filament_node(obj.active_material)
    body.operator_menu_enum("fdm_print.filament", "finish",
                            text=node["fdm_finish"] if node else "Choose Filament")
    if node:
        accent = silk_accent(node)
        body.prop(node.inputs["Color"], "default_value", text="Color 1" if accent is not None else "Color")
        if accent is not None:
            body.prop(accent, "default_value", text="Color 2")
        body.prop(node.inputs["SSS"], "default_value", text="SSS", slider=True)
