#!/usr/bin/env python3
"""Generate the CoCo keyboard FFC -> 2x8 header adapter projects in adapters/.

Each adapter is a thin card: 16 gold fingers (2.54 mm pitch, the end of a 16-way
0.1" FFC) on one edge, a 2x8 header on the other.  Finger n -> header pin n, the
same mapping as J1 -> J7/J8 on the main board.  Re-running regenerates the
schematic, footprint and an UNROUTED board (route with the autorouter afterwards).
"""
import os, uuid, re, pcbnew

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'adapters')
LIB = os.path.join(ROOT, 'coco_adapters.pretty')
SYMLIB = '/usr/share/kicad/symbols/Connector_Generic.kicad_sym'
FPLIB = '/usr/share/kicad/footprints'
N, P = 16, 2.54                     # fingers, finger pitch
W = N * P                           # card width = FFC width (40.64 mm)
FW, FL, FEDGE = 1.5, 6.0, 0.5       # finger width, length, gap to card edge
U = lambda: str(uuid.uuid4())

# ---------------------------------------------------------------- footprint
def write_finger_fp():
    name = 'CoCo_KB_EdgeFingers_1x16_P2.54mm'
    pads = ''
    for k in range(1, N + 1):
        x = (k - 1) * P - (N - 1) * P / 2
        pads += f'''\t(pad "{k}" smd rect (at {x:.3f} {-(FEDGE + FL / 2):.3f}) (size {FW} {FL}) (layers "F.Cu" "F.Mask") (uuid "{U()}"))\n'''
    x0, x1 = -W / 2, W / 2
    yt = -(FEDGE + FL)
    s = f'''(footprint "{name}"
\t(version 20241229)
\t(generator "gen_adapters.py")
\t(layer "F.Cu")
\t(descr "Card-edge fingers for the CoCo 3 keyboard FFC connector: 16 contacts, 2.54 mm pitch. Origin = centre of the card edge; the card extends toward -Y.")
\t(tags "edge connector FFC CoCo keyboard")
\t(attr smd exclude_from_pos_files exclude_from_bom)
\t(property "Reference" "J1" (at {x0 - 1.5:.2f} {yt / 2:.2f} 90) (layer "F.SilkS") (uuid "{U()}") (effects (font (size 1 1) (thickness 0.15))))
\t(property "Value" "{name}" (at 0 {yt - 1:.2f} 0) (layer "F.Fab") (uuid "{U()}") (effects (font (size 1 1) (thickness 0.15))))
\t(property "Footprint" "" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "{U()}") (effects (font (size 1.27 1.27))))
\t(property "Datasheet" "" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "{U()}") (effects (font (size 1.27 1.27))))
\t(property "Description" "" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "{U()}") (effects (font (size 1.27 1.27))))
\t(fp_text user "1" (at {-(N - 1) * P / 2:.3f} {yt - 0.9:.2f} 0) (layer "F.SilkS") (uuid "{U()}") (effects (font (size 0.8 0.8) (thickness 0.12))))
\t(fp_text user "16" (at {(N - 1) * P / 2:.3f} {yt - 0.9:.2f} 0) (layer "F.SilkS") (uuid "{U()}") (effects (font (size 0.8 0.8) (thickness 0.12))))
\t(fp_rect (start {x0:.3f} {yt - 0.25:.3f}) (end {x1:.3f} 0) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd") (uuid "{U()}"))
\t(fp_line (start {x0:.3f} 0) (end {x1:.3f} 0) (stroke (width 0.1) (type solid)) (layer "F.Fab") (uuid "{U()}"))
{pads})
'''
    os.makedirs(LIB, exist_ok=True)
    open(os.path.join(LIB, name + '.kicad_mod'), 'w').write(s)
    return name

# ---------------------------------------------------------------- schematic
def lib_symbol(name):
    s = open(SYMLIB).read()
    i = s.index(f'(symbol "{name}"'); d = 0
    for j in range(i, len(s)):
        d += {'(': 1, ')': -1}.get(s[j], 0)
        if d == 0: break
    blk = s[i:j + 1]
    pins = {m.group(4): (float(m.group(1)), float(m.group(2)), int(m.group(3)))
            for m in re.finditer(r'\(pin \w+ \w+\s*\(at ([\d.\-]+) ([\d.\-]+) (\d+)\).*?\(number "(\d+)"', blk, re.S)}
    return blk.replace(f'(symbol "{name}"', f'(symbol "Connector_Generic:{name}"', 1), pins

def prop(n, v, x, y, hide=False):
    h = '(hide yes) ' if hide else ''
    return f'\t\t(property "{n}" "{v}" (at {x:g} {y:g} 0) {h}(effects (font (size 1.27 1.27))))\n'

def symbol(lib, ref, val, fp, x, y, uid, root, bom='yes'):
    pins = ''.join(f'\t\t(pin "{n}" (uuid "{U()}"))\n' for n in range(1, N + 1))
    return (f'\t(symbol (lib_id "Connector_Generic:{lib}") (at {x:g} {y:g} 0) (unit 1) (exclude_from_sim no) '
            f'(in_bom {bom}) (on_board yes) (dnp no) (uuid "{uid}")\n'
            + prop('Reference', ref, x + 1.27, y - 22) + prop('Value', val, x + 1.27, y + 22)
            + prop('Footprint', fp, x, y, True) + prop('Datasheet', '~', x, y, True)
            + pins + f'\t\t(instances (project "{os.path.basename(root)}" (path "/{root_uuid[root]}" (reference "{ref}") (unit 1))))\n\t)\n')

def label(name, x, y, rot, just):
    return f'\t(label "{name}" (at {x:g} {y:g} {rot}) (effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid "{U()}"))\n'

root_uuid = {}

def write_sch(proj, title, hdr_fp, finger_fp, hdr_val):
    root_uuid[proj] = U()
    s1, p1 = lib_symbol('Conn_01x16')
    s2, p2 = lib_symbol('Conn_02x08_Odd_Even')
    u1, u2 = U(), U()
    body = ''
    X1, Y1, X2, Y2 = 50.8, 76.2, 127.0, 76.2
    body += symbol('Conn_01x16', 'J1', 'CoCo KB FFC fingers', f'coco_adapters:{finger_fp}', X1, Y1, u1, proj, bom='no')
    body += symbol('Conn_02x08_Odd_Even', 'J2', hdr_val, hdr_fp, X2, Y2, u2, proj)
    for n in range(1, N + 1):
        px, py, _ = p1[str(n)]
        body += label(f'KB{n}', X1 + px, Y1 - py, 180, 'right')
        px, py, rot = p2[str(n)]
        if rot == 0: body += label(f'KB{n}', X2 + px, Y2 - py, 180, 'right')
        else:        body += label(f'KB{n}', X2 + px, Y2 - py, 0, 'left')
    txt = (f'\t(text "Finger n -> header pin n (same as J1 -> J7/J8 on the CoCo Pico board).\\n'
           f'Pin 3 is not used by the CoCo; it is passed straight through." (at 50.8 114.3 0) '
           f'(effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "{U()}"))\n')
    s = (f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "10.0") (uuid "{root_uuid[proj]}") (paper "A4")\n'
         f'\t(title_block (title "{title}") (rev "1") (company "© 2025-2026 William Athing  CERN-OHL-P-2.0"))\n'
         f'\t(lib_symbols\n{s1}\n{s2}\n\t)\n{body}{txt}'
         f'\t(sheet_instances (path "/" (page "1")))\n)\n')
    open(os.path.join(ROOT, proj, proj + '.kicad_sch'), 'w').write(s)
    return u1, u2

# ---------------------------------------------------------------- board
def mm(v): return pcbnew.FromMM(v)

def write_pcb(proj, title, hdr_lib, hdr_name, pitch, finger_fp, u1, u2, label_txt):
    L = 24.0                                   # card length (header edge -> finger edge)
    b = pcbnew.BOARD()
    ds = b.GetDesignSettings()
    ds.m_CopperEdgeClearance = mm(0.3)
    ds.SetBoardThickness(mm(0.6))
    nc = ds.m_NetSettings.GetDefaultNetclass()
    nc.SetClearance(mm(0.2)); nc.SetTrackWidth(mm(0.25)); nc.SetViaDiameter(mm(0.6)); nc.SetViaDrill(mm(0.3))
    tb = b.GetTitleBlock(); tb.SetTitle(title); tb.SetRevision('1'); tb.SetCompany('© 2025-2026 William Athing  CERN-OHL-P-2.0')
    # outline
    r = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_RECTANGLE)
    r.SetStart(pcbnew.VECTOR2I(mm(0), mm(0))); r.SetEnd(pcbnew.VECTOR2I(mm(W), mm(L)))
    r.SetLayer(pcbnew.Edge_Cuts); r.SetWidth(mm(0.05)); b.Add(r)
    nets = {}
    for n in range(1, N + 1):
        ni = pcbnew.NETINFO_ITEM(b, f'/KB{n}'); b.Add(ni); nets[str(n)] = ni
    # fingers: origin at centre of the bottom edge
    f1 = pcbnew.FootprintLoad(LIB, finger_fp)
    f1.SetPosition(pcbnew.VECTOR2I(mm(W / 2), mm(L)))
    f1.SetReference('J1'); f1.SetValue('CoCo KB FFC fingers')
    f1.SetFPID(pcbnew.LIB_ID('coco_adapters', finger_fp))
    f1.SetPath(pcbnew.KIID_PATH(f'/{u1}'))
    b.Add(f1)
    # header: rotated 90 so pin 1 is at the left, odd row toward the fingers
    f2 = pcbnew.FootprintLoad(os.path.join(FPLIB, hdr_lib + '.pretty'), hdr_name)
    x0 = W / 2 - 3.5 * pitch
    f2.SetOrientationDegrees(90)
    f2.SetPosition(pcbnew.VECTOR2I(mm(x0), mm(3.0 + pitch)))
    f2.SetReference('J2'); f2.SetValue(label_txt)
    f2.SetFPID(pcbnew.LIB_ID(hdr_lib, hdr_name))
    f2.SetPath(pcbnew.KIID_PATH(f'/{u2}'))
    b.Add(f2)
    for fp in (f1, f2):
        for pad in fp.Pads():
            pad.SetNet(nets[pad.GetNumber()])
    # header pin-1 marker and labels
    def text(t, x, y, size=1.0, layer=pcbnew.F_SilkS, ang=0, mirror=False):
        tx = pcbnew.PCB_TEXT(b); tx.SetText(t); tx.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
        tx.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); tx.SetTextThickness(mm(size * 0.15))
        tx.SetLayer(layer); tx.SetTextAngleDegrees(ang); tx.SetMirrored(mirror); b.Add(tx)
    text('1', x0 - pitch / 2 - 1.2, 3.0 + pitch, 0.8)
    text(label_txt, W / 2, 11.0, 1.0)
    text('CONTACTS UP - finger 1 = CoCo KB pin 1', W / 2, 13.2, 0.8)
    text('github.com/wdathing/coco_keeb  CERN-OHL-P-2.0', W / 2, 12.0, 0.8, pcbnew.B_SilkS, mirror=True)
    f1.Reference().SetVisible(False)
    f2.Reference().SetPosition(pcbnew.VECTOR2I(mm(W / 2 + 4.5 * pitch + 1.6), mm(3.0 + pitch / 2)))
    f2.Reference().SetTextAngleDegrees(90)
    f2.Value().SetVisible(False)
    # keep-out over the mating area: no tracks/vias between or under the fingers
    z = pcbnew.ZONE(b)
    z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
    z.SetDoNotAllowPads(False); z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowFootprints(False)
    ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu); z.SetLayerSet(ls)
    z.SetZoneName('Finger mating area')
    ko = L - FEDGE - FL + 1.0
    o = z.Outline(); o.NewOutline()
    for x, y in ((0, ko), (W, ko), (W, L), (0, L)):
        o.Append(mm(x), mm(y))
    b.Add(z)
    path = os.path.join(ROOT, proj, proj + '.kicad_pcb')
    b.Save(path)
    return path

def write_project(proj):
    d = os.path.join(ROOT, proj)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'fp-lib-table'), 'w').write(
        '(fp_lib_table\n\t(version 7)\n\t(lib (name "coco_adapters")(type "KiCad")(uri "${KIPRJMOD}/../coco_adapters.pretty")(options "")(descr "CoCo adapter footprints"))\n)\n')
    pro = os.path.join(d, proj + '.kicad_pro')
    if not os.path.exists(pro):
        open(pro, 'w').write('{"meta": {"filename": "%s.kicad_pro", "version": 3}}\n' % proj)

if __name__ == '__main__':
    fpn = write_finger_fp()
    for proj, pitch, lib, hdr, lbl in [
        ('kb_ffc_to_2x8_2.54mm', 2.54, 'Connector_PinHeader_2.54mm', 'PinHeader_2x08_P2.54mm_Vertical', 'CoCo KB -> 2x8 2.54mm'),
        ('kb_ffc_to_2x8_2.00mm', 2.00, 'Connector_PinHeader_2.00mm', 'PinHeader_2x08_P2.00mm_Vertical', 'CoCo KB -> 2x8 2.0mm'),
    ]:
        write_project(proj)
        title = f'CoCo keyboard FFC to 2x8 {pitch:.2f}mm header'.replace('2.00mm', '2.0mm')
        u1, u2 = write_sch(proj, title, f'{lib}:{hdr}', fpn, lbl)
        print(write_pcb(proj, title, lib, hdr, pitch, fpn, u1, u2, lbl))
