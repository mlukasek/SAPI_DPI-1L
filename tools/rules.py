"""Design rules / net classes of DPI-1L (applied to the board and written to DPI-1.kicad_pro)."""
import pcbnew

mm = pcbnew.FromMM


def apply_rules(board, routing=False):
    """routing=True: slightly larger default clearance for Freerouting (it rounds below the limit)."""
    ds = board.GetDesignSettings()
    ns = ds.m_NetSettings
    dc = ns.GetDefaultNetclass()
    dc.SetTrackWidth(mm(0.25))
    # DPI-1L: more space between tracks (routing density is low)
    dc.SetClearance(mm(0.32 if routing else 0.3))
    dc.SetViaDiameter(mm(0.7))
    dc.SetViaDrill(mm(0.35))
    nc = pcbnew.NETCLASS('Power')
    nc.SetTrackWidth(mm(0.6))
    nc.SetClearance(mm(0.2))
    nc.SetViaDiameter(mm(1.0))
    nc.SetViaDrill(mm(0.5))
    ns.SetNetclass('Power', nc)
    n5 = pcbnew.NETCLASS('Power5V')
    n5.SetTrackWidth(mm(1.0))
    n5.SetClearance(mm(0.2))
    n5.SetViaDiameter(mm(1.0))
    n5.SetViaDrill(mm(0.5))
    ns.SetNetclass('Power5V', n5)
    sd = pcbnew.NETCLASS('SD')
    sd.SetTrackWidth(mm(0.25))
    sd.SetClearance(mm(0.2))     # microSD pads have only 0.25 mm gaps
    sd.SetViaDiameter(mm(0.7))
    sd.SetViaDrill(mm(0.35))
    ns.SetNetclass('SD', sd)
    ns.ClearNetclassPatternAssignments()
    ns.SetNetclassPatternAssignment('/SD_*', 'SD')
    for pat in ('+3V3', 'GND'):
        ns.SetNetclassPatternAssignment(pat, 'Power')
    for pat in ('+5V', '/VSYS'):
        ns.SetNetclassPatternAssignment(pat, 'Power5V')
    ds.m_MinClearance = mm(0.2)
    ds.m_TrackMinWidth = mm(0.15)
    ds.m_ViasMinSize = mm(0.6)
    ds.m_MinThroughDrill = mm(0.3)
    ds.m_CopperEdgeClearance = mm(0.5)
    ds.m_HoleClearance = mm(0.25)
    ds.m_HoleToHoleMin = mm(0.25)
    ds.m_MinResolvedSpokes = 1
