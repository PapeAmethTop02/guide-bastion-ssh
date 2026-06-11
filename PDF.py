from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import Flowable
import reportlab.rl_config

W, H = A4

# ── Couleurs ────────────────────────────────────────────────────────────────
C_DARK    = colors.HexColor("#1a1a2e")
C_PRIMARY = colors.HexColor("#16213e")
C_ACCENT  = colors.HexColor("#0f3460")
C_BLUE    = colors.HexColor("#2563eb")
C_LIGHT   = colors.HexColor("#e8f0fe")
C_TEAL    = colors.HexColor("#0d9488")
C_TEAL_L  = colors.HexColor("#e0f2f1")
C_AMBER   = colors.HexColor("#d97706")
C_AMBER_L = colors.HexColor("#fef3c7")
C_RED     = colors.HexColor("#dc2626")
C_RED_L   = colors.HexColor("#fee2e2")
C_GRAY    = colors.HexColor("#6b7280")
C_GRAY_L  = colors.HexColor("#f3f4f6")
C_GREEN   = colors.HexColor("#16a34a")
C_GREEN_L = colors.HexColor("#dcfce7")
C_WHITE   = colors.white
C_CODE_BG = colors.HexColor("#1e293b")
C_CODE_FG = colors.HexColor("#e2e8f0")

# ── Styles ───────────────────────────────────────────────────────────────────
def make_styles():
    s = getSampleStyleSheet()

    for _name in ("Bullet", "Code"):
        if _name in s.byName:
            del s.byName[_name]

    s.add(ParagraphStyle("Cover_Title",
        fontName="Helvetica-Bold", fontSize=28, textColor=C_WHITE,
        alignment=TA_CENTER, spaceAfter=8, leading=34))
    s.add(ParagraphStyle("Cover_Sub",
        fontName="Helvetica", fontSize=14, textColor=colors.HexColor("#93c5fd"),
        alignment=TA_CENTER, spaceAfter=6, leading=20))
    s.add(ParagraphStyle("Cover_Info",
        fontName="Helvetica", fontSize=11, textColor=colors.HexColor("#cbd5e1"),
        alignment=TA_CENTER, spaceAfter=4))

    s.add(ParagraphStyle("H1",
        fontName="Helvetica-Bold", fontSize=18, textColor=C_ACCENT,
        spaceBefore=22, spaceAfter=10, leading=24,
        borderPad=0))
    s.add(ParagraphStyle("H2",
        fontName="Helvetica-Bold", fontSize=14, textColor=C_BLUE,
        spaceBefore=16, spaceAfter=7, leading=18))
    s.add(ParagraphStyle("H3",
        fontName="Helvetica-Bold", fontSize=12, textColor=C_TEAL,
        spaceBefore=12, spaceAfter=5, leading=16))

    s.add(ParagraphStyle("Body",
        fontName="Helvetica", fontSize=10, textColor=C_PRIMARY,
        spaceAfter=6, leading=15, alignment=TA_JUSTIFY))
    s.add(ParagraphStyle("Bullet",
        fontName="Helvetica", fontSize=10, textColor=C_PRIMARY,
        spaceAfter=4, leading=14, leftIndent=16,
        bulletIndent=4, bulletFontName="Helvetica",
        bulletFontSize=10))
    s.add(ParagraphStyle("Code",
        fontName="Courier", fontSize=8.5, textColor=C_CODE_FG,
        backColor=C_CODE_BG, spaceAfter=2, leading=13,
        leftIndent=10, rightIndent=10,
        borderPad=4))
    s.add(ParagraphStyle("Caption",
        fontName="Helvetica-Oblique", fontSize=9, textColor=C_GRAY,
        alignment=TA_CENTER, spaceAfter=8))
    s.add(ParagraphStyle("TableHeader",
        fontName="Helvetica-Bold", fontSize=9, textColor=C_WHITE,
        alignment=TA_CENTER))
    s.add(ParagraphStyle("TableCell",
        fontName="Helvetica", fontSize=9, textColor=C_PRIMARY,
        alignment=TA_LEFT, leading=13))
    s.add(ParagraphStyle("Note",
        fontName="Helvetica-Oblique", fontSize=9.5, textColor=C_AMBER,
        spaceAfter=6, leading=14, leftIndent=10))
    s.add(ParagraphStyle("TOC_H1",
        fontName="Helvetica-Bold", fontSize=11, textColor=C_ACCENT,
        spaceAfter=5, leading=16))
    s.add(ParagraphStyle("TOC_H2",
        fontName="Helvetica", fontSize=10, textColor=C_PRIMARY,
        spaceAfter=3, leading=14, leftIndent=16))
    return s

S = make_styles()

# ── Helpers ──────────────────────────────────────────────────────────────────
def p(text, style="Body"): return Paragraph(text, S[style])
def sp(n=6): return Spacer(1, n)
def hr(color=C_BLUE, w=0.5): return HRFlowable(width="100%", thickness=w, color=color, spaceAfter=6)
def bullet(text): return Paragraph(f"<bullet>&bull;</bullet> {text}", S["Bullet"])
def code(text):
    lines = text.strip().split("\n")
    result = []
    for line in lines:
        result.append(Paragraph(line.replace(" ", "&nbsp;").replace("<","&lt;").replace(">","&gt;") or "&nbsp;", S["Code"]))
    return result
def note(text): return Paragraph(f"&#9432; {text}", S["Note"])

class ColorRect(Flowable):
    def __init__(self, w, h, fill, radius=4):
        self.w, self.h, self.fill, self.radius = w, h, fill, radius
    def draw(self):
        self.canv.setFillColor(self.fill)
        self.canv.roundRect(0, 0, self.w, self.h, self.radius, fill=1, stroke=0)

def badge(text, bg, fg=C_WHITE):
    return Table([[Paragraph(f"<b>{text}</b>", ParagraphStyle("b", fontName="Helvetica-Bold",
        fontSize=8, textColor=fg, alignment=TA_CENTER))]],
        colWidths=[3.5*cm],
        style=TableStyle([("BACKGROUND",(0,0),(-1,-1),bg),
                          ("ROUNDEDCORNERS",[3]),
                          ("TOPPADDING",(0,0),(-1,-1),3),
                          ("BOTTOMPADDING",(0,0),(-1,-1),3)]))

def info_box(title, content_paragraphs, color=C_LIGHT, border=C_BLUE):
    inner = [[p(title, "H3")]] + [[c] for c in content_paragraphs]
    t = Table(inner, colWidths=[14.5*cm],
        style=TableStyle([
            ("BACKGROUND",(0,0),(-1,-1), color),
            ("BOX",(0,0),(-1,-1),1.5, border),
            ("LEFTPADDING",(0,0),(-1,-1),12),
            ("RIGHTPADDING",(0,0),(-1,-1),12),
            ("TOPPADDING",(0,0),(-1,-1),8),
            ("BOTTOMPADDING",(0,0),(-1,-1),8),
            ("ROWBACKGROUNDS",(0,0),(-1,-1),[color]),
        ]))
    return t

def section_header(num, title):
    data = [[Paragraph(f"{num}", ParagraphStyle("sn", fontName="Helvetica-Bold",
                fontSize=16, textColor=C_WHITE, alignment=TA_CENTER)),
             Paragraph(title, ParagraphStyle("st", fontName="Helvetica-Bold",
                fontSize=16, textColor=C_WHITE))]]
    t = Table(data, colWidths=[1.2*cm, 13.3*cm],
        style=TableStyle([
            ("BACKGROUND",(0,0),(-1,-1), C_ACCENT),
            ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
            ("TOPPADDING",(0,0),(-1,-1),10),
            ("BOTTOMPADDING",(0,0),(-1,-1),10),
            ("LEFTPADDING",(0,0),(-1,-1),12),
            ("RIGHTPADDING",(0,0),(-1,-1),12),
            ("ROUNDEDCORNERS",[4]),
        ]))
    return t

def make_table(headers, rows, col_widths=None):
    data = [[Paragraph(h, S["TableHeader"]) for h in headers]]
    for row in rows:
        data.append([Paragraph(str(c), S["TableCell"]) for c in row])
    if col_widths is None:
        col_widths = [14.5*cm / len(headers)] * len(headers)
    t = Table(data, colWidths=col_widths,
        style=TableStyle([
            ("BACKGROUND",(0,0),(-1,0), C_ACCENT),
            ("ROWBACKGROUNDS",(0,1),(-1,-1),[C_WHITE, C_GRAY_L]),
            ("BOX",(0,0),(-1,-1),0.5, C_GRAY),
            ("INNERGRID",(0,0),(-1,-1),0.3, colors.HexColor("#d1d5db")),
            ("VALIGN",(0,0),(-1,-1),"TOP"),
            ("TOPPADDING",(0,0),(-1,-1),5),
            ("BOTTOMPADDING",(0,0),(-1,-1),5),
            ("LEFTPADDING",(0,0),(-1,-1),8),
            ("RIGHTPADDING",(0,0),(-1,-1),8),
        ]))
    return t

# ── Page callbacks ────────────────────────────────────────────────────────────
def on_page(canvas, doc):
    canvas.saveState()
    # Footer bar
    canvas.setFillColor(C_ACCENT)
    canvas.rect(0, 0, W, 1*cm, fill=1, stroke=0)
    canvas.setFillColor(C_WHITE)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(1.5*cm, 0.35*cm, "Bastion SSH — Guide technique complet")
    canvas.drawRightString(W - 1.5*cm, 0.35*cm, f"Page {doc.page}")
    # Top line
    canvas.setStrokeColor(C_BLUE)
    canvas.setLineWidth(2)
    canvas.line(1.5*cm, H - 1.2*cm, W - 1.5*cm, H - 1.2*cm)
    canvas.restoreState()

def on_cover(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(C_DARK)
    canvas.rect(0, 0, W, H, fill=1, stroke=0)
    canvas.setFillColor(C_ACCENT)
    canvas.rect(0, H*0.52, W, H*0.48, fill=1, stroke=0)
    canvas.setFillColor(C_BLUE)
    canvas.rect(0, H*0.50, W, 0.6*cm, fill=1, stroke=0)
    canvas.restoreState()

# ── Contenu ───────────────────────────────────────────────────────────────────
def build():
    doc = SimpleDocTemplate(
        "guide_bastion_ssh.pdf",
        pagesize=A4,
        leftMargin=1.5*cm, rightMargin=1.5*cm,
        topMargin=1.8*cm, bottomMargin=1.8*cm,
    )

    story = []

    # ══════════════════════════════════════════════════════════════════════════
    # PAGE DE COUVERTURE
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Spacer(1, 3.5*cm))
    story.append(p("BASTION SSH", "Cover_Title"))
    story.append(p("Authentification par certificats &amp; Audit de sessions", "Cover_Sub"))
    story.append(sp(10))
    story.append(p("Guide technique complet — Sujet 2", "Cover_Info"))
    story.append(sp(4))
    story.append(p("Architecture · Déploiement · Phase 1 détaillée · Plan de présentation", "Cover_Info"))
    story.append(sp(40))

    cover_data = [
        ["Projet", "Administration sécurisée par bastion SSH"],
        ["Technologies", "OpenSSH CA · Teleport · OpenLDAP · Vagrant"],
        ["Niveau", "Avancé — Sécurité des systèmes"],
        ["VMs requises", "5 machines virtuelles (3 Go RAM)"],
    ]
    ct = Table(cover_data, colWidths=[4*cm, 10.5*cm],
        style=TableStyle([
            ("BACKGROUND",(0,0),(0,-1), C_BLUE),
            ("BACKGROUND",(1,0),(1,-1), colors.HexColor("#1e3a5f")),
            ("TEXTCOLOR",(0,0),(-1,-1), C_WHITE),
            ("FONTNAME",(0,0),(0,-1), "Helvetica-Bold"),
            ("FONTNAME",(1,0),(1,-1), "Helvetica"),
            ("FONTSIZE",(0,0),(-1,-1), 10),
            ("TOPPADDING",(0,0),(-1,-1), 8),
            ("BOTTOMPADDING",(0,0),(-1,-1), 8),
            ("LEFTPADDING",(0,0),(-1,-1), 12),
            ("INNERGRID",(0,0),(-1,-1), 0.3, colors.HexColor("#2d5a8e")),
        ]))
    story.append(ct)
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # TABLE DES MATIÈRES
    # ══════════════════════════════════════════════════════════════════════════
    story.append(sp(10))
    story.append(p("Table des matières", "H1"))
    story.append(hr())
    story.append(sp(6))

    toc = [
        ("1.", "Présentation du sujet et objectifs", True),
        ("2.", "Architecture globale du système", True),
        ("3.", "Les trois piliers du projet", True),
        ("  3.1", "Certificats SSH éphémères", False),
        ("  3.2", "Intégration LDAP", False),
        ("  3.3", "Enregistrement des sessions", False),
        ("4.", "Choix technologiques", True),
        ("5.", "Les livrables attendus", True),
        ("6.", "Plan de réalisation — 5 phases", True),
        ("7.", "Prérequis pour réaliser le projet", True),
        ("8.", "Phase 1 — Infrastructure de base (guide détaillé)", True),
        ("  8.1", "Topologie réseau", False),
        ("  8.2", "Vagrantfile complet", False),
        ("  8.3", "Scripts de provisionnement", False),
        ("  8.4", "Tests de connectivité", False),
        ("  8.5", "Configuration ProxyJump SSH", False),
        ("9.", "Plan de présentation", True),
    ]
    for num, title, is_h1 in toc:
        style = "TOC_H1" if is_h1 else "TOC_H2"
        story.append(p(f"{num}&nbsp;&nbsp;&nbsp;{title}", style))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 1 — PRÉSENTATION
    # ══════════════════════════════════════════════════════════════════════════
    story.append(section_header("1", "Présentation du sujet et objectifs"))
    story.append(sp(10))

    story.append(p("H1", "H1"))
    story.append(p("""Ce projet consiste à mettre en place un <b>point d'entrée unique et sécurisé</b> 
    pour l'administration distante de serveurs Linux. L'approche traditionnelle — chaque administrateur 
    dispose d'une clé SSH permanente déposée sur chaque serveur — présente des risques majeurs : 
    prolifération des clés, absence de traçabilité, révocation difficile."""))
    story.append(sp(6))
    story.append(p("""La solution proposée repose sur trois innovations fondamentales par rapport à une 
    infrastructure SSH classique :"""))
    story.append(bullet("Remplacement des clés SSH permanentes par des <b>certificats éphémères</b> (durée de vie &lt; 24h)"))
    story.append(bullet("Centralisation de l'accès via un <b>bastion</b> — point de passage obligatoire"))
    story.append(bullet("Enregistrement complet de <b>toutes les sessions</b> pour auditabilité"))
    story.append(sp(10))

    story.append(p("Périmètre du projet", "H2"))
    perim_data = [
        ["Composant", "Description", "Priorité"],
        ["Bastion SSH", "Teleport ou OpenSSH avec CA custom", "Coeur"],
        ["Certificats éphémères", "Durée de vie < 24h, signés par CA interne", "Coeur"],
        ["Intégration LDAP", "Autorisation basée sur les groupes annuaire", "Coeur"],
        ["Enregistrement sessions", "Logs complets avec timestamps", "Coeur"],
        ["Politique RBAC", "Qui accède à quoi dans quelles conditions", "Coeur"],
        ["Enreg. vidéo (asciinema)", "Rejeu visuel des sessions terminal", "Extension"],
        ["Alertes commandes", "Détection sudo, rm -rf, etc.", "Extension"],
        ["Délégation temporaire", "Accès ponctuel via annuaire externe", "Extension"],
    ]
    story.append(make_table(
        ["Composant", "Description", "Priorité"],
        perim_data[1:],
        [4.5*cm, 7.5*cm, 2.5*cm]
    ))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 2 — ARCHITECTURE
    # ══════════════════════════════════════════════════════════════════════════
    story.append(section_header("2", "Architecture globale du système"))
    story.append(sp(10))

    story.append(p("Vue d'ensemble des flux réseau", "H2"))
    story.append(p("""L'architecture est segmentée en <b>trois zones réseau distinctes</b> séparées par des 
    firewalls. Cette séparation est la pierre angulaire de la sécurité : aucun administrateur ne peut 
    jamais atteindre un serveur de production directement."""))
    story.append(sp(8))

    # Schéma ASCII dans une box stylée
    arch_lines = [
        "  ┌─────────────────────────────────────────────────────────┐",
        "  │                    ZONE EXTERNE                        │",
        "  │   [poste-admin]  192.168.10.10                         │",
        "  │        │  SSH / HTTPS                                  │",
        "  └────────┼────────────────────────────────────────────────┘",
        "           │",
        "     ┌─────▼──────┐",
        "     │  FIREWALL  │  Port 22 entrant uniquement",
        "     └─────┬──────┘",
        "           │",
        "  ┌────────┼────────────────────────────────────────────────┐",
        "  │        │             DMZ                                │",
        "  │  ┌─────▼──────────────┐   ┌────────────────────────┐   │",
        "  │  │  BASTION           │◄──►│  LDAP / OpenLDAP       │   │",
        "  │  │  192.168.20.10     │   │  192.168.20.20         │   │",
        "  │  │  Teleport / CA SSH │   │  Groupes & utilisateurs│   │",
        "  │  └─────┬──────────────┘   └────────────────────────┘   │",
        "  └────────┼────────────────────────────────────────────────┘",
        "           │",
        "     ┌─────▼──────┐",
        "     │  FIREWALL  │  SSH uniquement depuis bastion",
        "     └─────┬──────┘",
        "           │",
        "  ┌────────┼────────────────────────────────────────────────┐",
        "  │        │          RÉSEAU INTERNE                        │",
        "  │  [web-prod-01]  [db-prod-01]  [monitoring]             │",
        "  │  192.168.30.10  192.168.30.20  192.168.30.30           │",
        "  └─────────────────────────────────────────────────────────┘",
    ]

    arch_content = []
    for line in arch_lines:
        arch_content.append(Paragraph(
            line.replace(" ", "&nbsp;"),
            ParagraphStyle("arch", fontName="Courier", fontSize=8,
                textColor=colors.HexColor("#e2e8f0"), leading=12)
        ))

    arch_table = Table([[arch_content]],
        colWidths=[14.5*cm],
        style=TableStyle([
            ("BACKGROUND",(0,0),(-1,-1), C_CODE_BG),
            ("TOPPADDING",(0,0),(-1,-1), 12),
            ("BOTTOMPADDING",(0,0),(-1,-1), 12),
            ("LEFTPADDING",(0,0),(-1,-1), 12),
            ("RIGHTPADDING",(0,0),(-1,-1), 12),
            ("ROUNDEDCORNERS",[4]),
        ]))
    story.append(arch_table)
    story.append(sp(8))
    story.append(p("Figure 1 — Architecture réseau segmentée en 3 zones", "Caption"))
    story.append(sp(8))

    story.append(p("Tableau des flux réseau", "H2"))
    flux_rows = [
        ["poste-admin → bastion", "192.168.10.10", "192.168.10.20", "TCP/22", "SSH avec certificat"],
        ["bastion → ldap-server", "192.168.20.10", "192.168.20.20", "TCP/389", "Requêtes LDAP auth"],
        ["bastion → web-prod", "192.168.20.10", "192.168.30.10", "TCP/22", "ProxyJump SSH"],
        ["bastion → db-prod", "192.168.20.10", "192.168.30.20", "TCP/22", "ProxyJump SSH"],
        ["web-prod → bastion", "192.168.30.10", "192.168.20.10", "INTERDIT", "Aucun flux retour"],
    ]
    story.append(make_table(
        ["Flux", "Source", "Destination", "Port", "Description"],
        flux_rows,
        [3.5*cm, 2.5*cm, 2.5*cm, 2*cm, 4*cm]
    ))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 3 — TROIS PILIERS
    # ══════════════════════════════════════════════════════════════════════════
    story.append(section_header("3", "Les trois piliers du projet"))
    story.append(sp(10))

    story.append(p("3.1 — Certificats SSH éphémères", "H2"))
    story.append(p("""Une <b>clé SSH classique</b> est permanente : une fois déposée dans <i>authorized_keys</i>, 
    elle donne accès indéfiniment. Si elle est volée ou compromise, l'attaquant dispose d'un accès 
    sans limite de temps."""))
    story.append(sp(4))
    story.append(p("""Un <b>certificat SSH éphémère</b> fonctionne différemment : la clé publique de 
    l'utilisateur est signée par une Autorité de Certification (CA) et le certificat contient une 
    date d'expiration stricte (par exemple 8 heures). Passé ce délai, le certificat devient invalide 
    automatiquement, sans aucune action manuelle."""))
    story.append(sp(6))

    flux_cert = [
        ["Étape", "Action", "Acteur"],
        ["1", "Alice s'authentifie auprès de la CA (MFA)", "Alice + CA"],
        ["2", "La CA signe un certificat valable 8h pour Alice", "CA SSH"],
        ["3", "Alice utilise ce certificat pour se connecter au bastion", "Alice → Bastion"],
        ["4", "Le bastion vérifie la signature de la CA", "Bastion"],
        ["5", "Accès accordé — session enregistrée", "Bastion"],
        ["6", "8h plus tard, le certificat expire automatiquement", "Automatique"],
    ]
    story.append(make_table(
        ["Étape", "Action", "Acteur"],
        flux_cert[1:],
        [1.5*cm, 9.5*cm, 3.5*cm]
    ))
    story.append(sp(6))
    story.append(note("Avantage clé : même si le certificat est intercepté, il devient inutile après expiration. La révocation est immédiate en blacklistant l'identifiant du certificat dans la KRL (Key Revocation List)."))

    story.append(sp(10))
    story.append(p("3.2 — Intégration LDAP pour l'autorisation", "H2"))
    story.append(p("""LDAP (Lightweight Directory Access Protocol) est l'annuaire d'entreprise qui centralise 
    les identités. Le bastion l'interroge pour déterminer <b>ce qu'un utilisateur a le droit de faire</b>, 
    pas seulement qui il est (authentification vs autorisation)."""))
    story.append(sp(6))

    rbac_rows = [
        ["admins-linux", "Tous les serveurs", "Sudo autorisé", "Complète"],
        ["devops", "web-prod uniquement", "Pas de sudo", "Restreinte"],
        ["readonly", "monitoring uniquement", "Lecture seule", "Minimale"],
        ["dba", "db-prod uniquement", "Port 5432 uniquement", "Spécialisée"],
    ]
    story.append(make_table(
        ["Groupe LDAP", "Serveurs accessibles", "Droits", "Élévation"],
        rbac_rows,
        [3.5*cm, 4*cm, 3.5*cm, 3.5*cm]
    ))

    story.append(sp(10))
    story.append(p("3.3 — Enregistrement complet des sessions", "H2"))
    story.append(p("""Chaque session SSH est <b>enregistrée intégralement</b> : commandes tapées, 
    sorties affichées, timestamps précis. Ces enregistrements servent à l'audit de conformité, 
    à l'investigation post-incident et à la détection d'actions malveillantes."""))
    story.append(sp(4))
    story.append(bullet("Format <b>asciinema</b> : permet de rejouer une session comme une vidéo"))
    story.append(bullet("Logs structurés avec : utilisateur, IP source, serveur cible, durée, commandes"))
    story.append(bullet("Alertes automatiques sur commandes sensibles : <i>sudo, rm -rf, chmod 777, passwd</i>"))
    story.append(bullet("Stockage immuable : les enregistrements ne peuvent pas être modifiés"))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 4 — CHOIX TECHNOLOGIQUES
    # ══════════════════════════════════════════════════════════════════════════
    story.append(section_header("4", "Choix technologiques"))
    story.append(sp(10))

    story.append(p("Comparaison Teleport vs OpenSSH+CA custom", "H2"))
    tech_rows = [
        ["Complexité installation", "Moyenne (binaire unique)", "Élevée (scripts manuels)"],
        ["Interface Web", "Incluse nativement", "Aucune"],
        ["Enregistrement sessions", "Natif et structuré", "Manuel (tty-rec, script)"],
        ["Intégration LDAP/SSO", "Natif (GitHub, Google, LDAP)", "Manuel (PAM)"],
        ["Alertes sur commandes", "Enhanced Session Recording", "Manuel (auditd)"],
        ["Délégation temporaire", "Access Requests intégrées", "Scripts custom"],
        ["Courbe d'apprentissage", "Documentation riche", "Nécessite expertise SSH"],
        ["Usage recommandé", "Solution production complète", "Compréhension des bases"],
    ]
    story.append(make_table(
        ["Critère", "Teleport", "OpenSSH + CA custom"],
        tech_rows,
        [4.5*cm, 5*cm, 5*cm]
    ))
    story.append(sp(8))
    story.append(info_box(
        "Stratégie recommandée pour ce projet",
        [p("""Implémenter <b>les deux approches</b> dans cet ordre :<br/>
        1. <b>OpenSSH + CA custom</b> (Phase 2) — pour comprendre en profondeur les mécanismes 
        cryptographiques, la génération de CA, la signature et la révocation.<br/>
        2. <b>Teleport</b> (Phase 3) — pour la solution production complète avec interface web, 
        enregistrement natif et LDAP intégré.""")],
        C_TEAL_L, C_TEAL
    ))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 5 — LIVRABLES
    # ══════════════════════════════════════════════════════════════════════════
    story.append(section_header("5", "Les livrables attendus"))
    story.append(sp(10))

    livrable_rows = [
        ["L1", "Architecture et schéma des flux",
         "Diagramme réseau + tableau des flux avec justifications"],
        ["L2", "Documentation de la CA SSH",
         "Génération, signature, vérification, révocation (KRL)"],
        ["L3", "Politique d'accès RBAC",
         "Document écrit : qui accède à quoi, dans quelles conditions"],
        ["L4", "Scénario d'investigation post-incident",
         "Démonstration complète à partir des enregistrements de session"],
    ]
    story.append(make_table(
        ["#", "Livrable", "Contenu attendu"],
        livrable_rows,
        [1*cm, 5*cm, 8.5*cm]
    ))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 6 — PLAN DE RÉALISATION
    # ══════════════════════════════════════════════════════════════════════════
    story.append(section_header("6", "Plan de réalisation — 5 phases"))
    story.append(sp(10))

    phases = [
        ("Phase 1", "Infrastructure de base", "2–3 jours", C_BLUE,
         "Monter les 5 VMs avec Vagrant/VirtualBox. Réseau segmenté en 3 zones. "
         "Tests de connectivité et d'isolation réseau."),
        ("Phase 2", "CA SSH manuelle", "1–2 jours", C_TEAL,
         "Génération de la CA avec OpenSSH. Signature de certificats utilisateurs. "
         "Tests de connexion par certificat. Procédure de révocation (KRL)."),
        ("Phase 3", "Déploiement Teleport", "2–3 jours", C_AMBER,
         "Installation de Teleport sur le bastion. Configuration LDAP. "
         "Définition des rôles RBAC. Activation de l'enregistrement de sessions."),
        ("Phase 4", "Extensions", "1–2 jours", colors.HexColor("#7c3aed"),
         "Alertes sur commandes sensibles. Enregistrement asciinema. "
         "Délégation temporaire d'accès."),
        ("Phase 5", "Scénario d'investigation", "1 jour", C_RED,
         "Simulation d'un incident. Investigation à partir des enregistrements. "
         "Rédaction du rapport post-incident."),
    ]

    for phase, title, duree, color, desc in phases:
        data = [[
            Paragraph(phase, ParagraphStyle("ph", fontName="Helvetica-Bold",
                fontSize=10, textColor=C_WHITE, alignment=TA_CENTER)),
            Paragraph(f"<b>{title}</b><br/>{desc}",
                ParagraphStyle("pd", fontName="Helvetica", fontSize=10,
                    textColor=C_PRIMARY, leading=14)),
            Paragraph(duree, ParagraphStyle("dur", fontName="Helvetica-Bold",
                fontSize=10, textColor=color, alignment=TA_CENTER)),
        ]]
        t = Table(data, colWidths=[2.5*cm, 9.5*cm, 2.5*cm],
            style=TableStyle([
                ("BACKGROUND",(0,0),(0,0), color),
                ("BACKGROUND",(1,0),(2,0), C_GRAY_L),
                ("BOX",(0,0),(-1,-1),0.5, color),
                ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
                ("TOPPADDING",(0,0),(-1,-1),10),
                ("BOTTOMPADDING",(0,0),(-1,-1),10),
                ("LEFTPADDING",(0,0),(-1,-1),10),
                ("RIGHTPADDING",(0,0),(-1,-1),10),
            ]))
        story.append(t)
        story.append(sp(6))

    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 7 — PRÉREQUIS
    # ══════════════════════════════════════════════════════════════════════════
    story.append(section_header("7", "Prérequis pour réaliser le projet"))
    story.append(sp(10))

    story.append(p("Prérequis matériels", "H2"))
    mat_rows = [
        ["RAM", "8 Go minimum", "16 Go recommandé", "Les 5 VMs consomment ~3–4 Go"],
        ["Disque", "20 Go libres", "40 Go recommandé", "Images Ubuntu + snapshots"],
        ["CPU", "4 coeurs minimum", "6–8 coeurs", "Virtualisation HW activée (VT-x/AMD-V)"],
        ["Réseau", "Connexion internet", "—", "Téléchargement image Ubuntu 22.04"],
    ]
    story.append(make_table(
        ["Ressource", "Minimum", "Recommandé", "Remarque"],
        mat_rows,
        [2.5*cm, 3*cm, 3.5*cm, 5.5*cm]
    ))
    story.append(sp(10))

    story.append(p("Logiciels à installer sur la machine hôte", "H2"))
    soft_rows = [
        ["VirtualBox", "7.0+", "virtualbox.org", "Hyperviseur type 2"],
        ["Vagrant", "2.3+", "vagrantup.com", "Automatisation des VMs"],
        ["Git", "2.x", "git-scm.com", "Gestion du code et configs"],
        ["OpenSSH client", "8.x+", "Inclus Linux/Mac", "Client SSH pour les tests"],
        ["VS Code (optionnel)", "Dernière", "code.visualstudio.com", "Édition des fichiers de config"],
    ]
    story.append(make_table(
        ["Logiciel", "Version", "Source", "Rôle"],
        soft_rows,
        [3.5*cm, 2*cm, 4*cm, 5*cm]
    ))
    story.append(sp(10))

    story.append(p("Connaissances recommandées", "H2"))
    story.append(bullet("Linux de base : navigation shell, droits fichiers, services systemd"))
    story.append(bullet("SSH fondamentaux : génération de clés, config ~/.ssh/config, authorized_keys"))
    story.append(bullet("Réseau de base : notions de sous-réseaux IP, ports, firewall"))
    story.append(bullet("YAML/Ruby basique : pour lire/modifier le Vagrantfile"))
    story.append(sp(6))
    story.append(info_box(
        "Vérification de la virtualisation matérielle",
        [p("""Avant de commencer, vérifier que la virtualisation est activée dans le BIOS/UEFI :<br/>
        <b>Linux :</b> <i>egrep -c '(vmx|svm)' /proc/cpuinfo</i> — doit retourner &gt; 0<br/>
        <b>Windows :</b> Gestionnaire des tâches &gt; Performance &gt; CPU &gt; Virtualisation : Activée<br/>
        <b>Mac (Intel) :</b> activée par défaut""")],
        C_AMBER_L, C_AMBER
    ))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 8 — PHASE 1 DÉTAILLÉE
    # ══════════════════════════════════════════════════════════════════════════
    story.append(section_header("8", "Phase 1 — Infrastructure de base (guide détaillé)"))
    story.append(sp(10))

    story.append(p("""Cette phase constitue la fondation de tout le projet. Elle consiste à créer 
    5 machines virtuelles interconnectées selon une topologie réseau segmentée. Une fois cette phase 
    terminée, tu disposes d'un environnement isolé, prêt à recevoir le bastion SSH."""))
    story.append(sp(8))

    story.append(p("8.1 — Topologie réseau détaillée", "H2"))
    net_rows = [
        ["net-externe", "192.168.10.0/24", "poste-admin (10), bastion (20)", "Simule internet"],
        ["net-dmz", "192.168.20.0/24", "bastion (10), ldap-server (20)", "Zone démilitarisée"],
        ["net-interne", "192.168.30.0/24", "bastion (10), web-prod (20), db-prod (30)", "Production"],
    ]
    story.append(make_table(
        ["Réseau virtuel", "Plage IP", "Machines connectées", "Rôle"],
        net_rows,
        [3*cm, 3.5*cm, 5*cm, 3*cm]
    ))
    story.append(sp(6))
    story.append(note("Le bastion est la seule machine connectée aux 3 réseaux simultanément. C'est ce qui lui permet d'être le relais obligatoire entre la zone externe et le réseau interne."))
    story.append(sp(10))

    story.append(p("Tableau des 5 VMs", "H2"))
    vm_rows = [
        ["poste-admin", "192.168.10.10", "Zone externe", "512 Mo", "1", "Poste de l'administrateur"],
        ["bastion", "192.168.10.20\n192.168.20.10\n192.168.30.10", "DMZ (3 interfaces)", "1024 Mo", "2", "Coeur du système"],
        ["ldap-server", "192.168.20.20", "DMZ", "512 Mo", "1", "Annuaire OpenLDAP"],
        ["web-prod-01", "192.168.30.20", "Interne", "512 Mo", "1", "Serveur web cible"],
        ["db-prod-01", "192.168.30.30", "Interne", "512 Mo", "1", "Base de données cible"],
    ]
    story.append(make_table(
        ["VM", "IP(s)", "Zone", "RAM", "CPU", "Rôle"],
        vm_rows,
        [2.5*cm, 3*cm, 2*cm, 1.5*cm, 1*cm, 4.5*cm]
    ))
    story.append(PageBreak())

    story.append(p("8.2 — Structure du projet et Vagrantfile", "H2"))
    story.append(p("Crée la structure de dossiers suivante sur ta machine hôte :"))
    story.append(sp(4))
    story.append(Table([[x] for x in code("""bastion-lab/
├── Vagrantfile
└── scripts/
    ├── poste-admin.sh
    ├── bastion.sh
    ├── ldap-server.sh
    └── prod-server.sh""")],
        colWidths=[14.5*cm],
        style=TableStyle([
            ("BACKGROUND",(0,0),(-1,-1), C_CODE_BG),
            ("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),
            ("LEFTPADDING",(0,0),(-1,-1),10),("RIGHTPADDING",(0,0),(-1,-1),10),
            ("ROUNDEDCORNERS",[4]),
        ])))
    story.append(sp(8))

    story.append(p("Contenu du Vagrantfile complet :", "H3"))
    vagrantfile_lines = [
        "# bastion-lab/Vagrantfile",
        "Vagrant.configure('2') do |config|",
        "  config.vm.box = 'ubuntu/jammy64'   # Ubuntu 22.04 LTS",
        "",
        "  # ── VM 1 : poste-admin ──────────────────────────────",
        "  config.vm.define 'poste-admin' do |m|",
        "    m.vm.hostname = 'poste-admin'",
        "    m.vm.network 'private_network',",
        "      ip: '192.168.10.10',",
        "      virtualbox__intnet: 'net-externe'",
        "    m.vm.provider 'virtualbox' do |vb|",
        "      vb.name   = 'poste-admin'",
        "      vb.memory = 512",
        "      vb.cpus   = 1",
        "    end",
        "    m.vm.provision 'shell', path: 'scripts/poste-admin.sh'",
        "  end",
        "",
        "  # ── VM 2 : bastion (3 interfaces réseau) ─────────────",
        "  config.vm.define 'bastion' do |m|",
        "    m.vm.hostname = 'bastion'",
        "    m.vm.network 'private_network',",
        "      ip: '192.168.10.20', virtualbox__intnet: 'net-externe'",
        "    m.vm.network 'private_network',",
        "      ip: '192.168.20.10', virtualbox__intnet: 'net-dmz'",
        "    m.vm.network 'private_network',",
        "      ip: '192.168.30.10', virtualbox__intnet: 'net-interne'",
        "    m.vm.provider 'virtualbox' do |vb|",
        "      vb.name   = 'bastion'",
        "      vb.memory = 1024",
        "      vb.cpus   = 2",
        "    end",
        "    m.vm.provision 'shell', path: 'scripts/bastion.sh'",
        "  end",
        "",
        "  # ── VM 3 : ldap-server ───────────────────────────────",
        "  config.vm.define 'ldap-server' do |m|",
        "    m.vm.hostname = 'ldap-server'",
        "    m.vm.network 'private_network',",
        "      ip: '192.168.20.20', virtualbox__intnet: 'net-dmz'",
        "    m.vm.provider 'virtualbox' do |vb|",
        "      vb.name = 'ldap-server'; vb.memory = 512; vb.cpus = 1",
        "    end",
        "    m.vm.provision 'shell', path: 'scripts/ldap-server.sh'",
        "  end",
        "",
        "  # ── VM 4 : web-prod-01 ───────────────────────────────",
        "  config.vm.define 'web-prod' do |m|",
        "    m.vm.hostname = 'web-prod-01'",
        "    m.vm.network 'private_network',",
        "      ip: '192.168.30.20', virtualbox__intnet: 'net-interne'",
        "    m.vm.provider 'virtualbox' do |vb|",
        "      vb.name = 'web-prod-01'; vb.memory = 512; vb.cpus = 1",
        "    end",
        "    m.vm.provision 'shell', path: 'scripts/prod-server.sh'",
        "  end",
        "",
        "  # ── VM 5 : db-prod-01 ────────────────────────────────",
        "  config.vm.define 'db-prod' do |m|",
        "    m.vm.hostname = 'db-prod-01'",
        "    m.vm.network 'private_network',",
        "      ip: '192.168.30.30', virtualbox__intnet: 'net-interne'",
        "    m.vm.provider 'virtualbox' do |vb|",
        "      vb.name = 'db-prod-01'; vb.memory = 512; vb.cpus = 1",
        "    end",
        "    m.vm.provision 'shell', path: 'scripts/prod-server.sh'",
        "  end",
        "",
        "end",
    ]
    story.append(Table([[x] for x in code("\n".join(vagrantfile_lines))],
        colWidths=[14.5*cm],
        style=TableStyle([
            ("BACKGROUND",(0,0),(-1,-1), C_CODE_BG),
            ("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),
            ("LEFTPADDING",(0,0),(-1,-1),10),("RIGHTPADDING",(0,0),(-1,-1),10),
            ("ROUNDEDCORNERS",[4]),
        ])))
    story.append(PageBreak())

    story.append(p("8.3 — Scripts de provisionnement", "H2"))

    story.append(p("scripts/poste-admin.sh", "H3"))
    story.append(Table([[x] for x in code("""#!/bin/bash
apt-get update -qq
apt-get install -y openssh-client curl vim

# Créer une paire de clés ED25519 pour l'admin
sudo -u vagrant ssh-keygen -t ed25519 \\
  -f /home/vagrant/.ssh/id_ed25519 \\
  -N "" -C "admin@poste-admin"

echo "poste-admin pret" >> /etc/motd
echo "✅ Poste admin configuré" """)],
        colWidths=[14.5*cm],
        style=TableStyle([
            ("BACKGROUND",(0,0),(-1,-1), C_CODE_BG),
            ("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),
            ("LEFTPADDING",(0,0),(-1,-1),10),("ROUNDEDCORNERS",[4]),
        ])))
    story.append(sp(8))

    story.append(p("scripts/bastion.sh", "H3"))
    story.append(Table([[x] for x in code("""#!/bin/bash
apt-get update -qq
apt-get install -y openssh-server ufw fail2ban

# Activer le routage IP (nécessaire pour relayer SSH)
echo "net.ipv4.ip_forward=1" >> /etc/sysctl.conf
sysctl -p

# Configuration SSH sécurisée
cat > /etc/ssh/sshd_config.d/bastion.conf << 'EOF'
PasswordAuthentication yes    # temporaire pour setup initial
PermitRootLogin no
MaxAuthTries 3
AllowAgentForwarding yes
AllowTcpForwarding yes        # nécessaire pour ProxyJump
LogLevel VERBOSE              # journalisation maximale
EOF

# Firewall : SSH entrant uniquement
ufw --force enable
ufw allow 22/tcp comment "SSH admin entrant"
ufw default deny incoming
ufw default allow outgoing

systemctl restart ssh
echo "✅ Bastion configuré" """)],
        colWidths=[14.5*cm],
        style=TableStyle([
            ("BACKGROUND",(0,0),(-1,-1), C_CODE_BG),
            ("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),
            ("LEFTPADDING",(0,0),(-1,-1),10),("ROUNDEDCORNERS",[4]),
        ])))
    story.append(sp(8))

    story.append(p("scripts/ldap-server.sh", "H3"))
    story.append(Table([[x] for x in code("""#!/bin/bash
apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y slapd ldap-utils

# Créer la structure LDAP de base
cat > /tmp/base.ldif << 'EOF'
dn: ou=users,dc=bastion,dc=lab
objectClass: organizationalUnit
ou: users

dn: ou=groups,dc=bastion,dc=lab
objectClass: organizationalUnit
ou: groups

dn: cn=admins-linux,ou=groups,dc=bastion,dc=lab
objectClass: posixGroup
cn: admins-linux
gidNumber: 2000

dn: cn=devops,ou=groups,dc=bastion,dc=lab
objectClass: posixGroup
cn: devops
gidNumber: 2001

dn: uid=alice,ou=users,dc=bastion,dc=lab
objectClass: inetOrgPerson
objectClass: posixAccount
uid: alice
cn: Alice Dupont
sn: Dupont
uidNumber: 1001
gidNumber: 2000
homeDirectory: /home/alice
loginShell: /bin/bash
EOF

ldapadd -x -D "cn=admin,dc=bastion,dc=lab" -w adminpassword -f /tmp/base.ldif
echo "✅ LDAP configuré — domaine bastion.lab" """)],
        colWidths=[14.5*cm],
        style=TableStyle([
            ("BACKGROUND",(0,0),(-1,-1), C_CODE_BG),
            ("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),
            ("LEFTPADDING",(0,0),(-1,-1),10),("ROUNDEDCORNERS",[4]),
        ])))
    story.append(sp(8))

    story.append(p("scripts/prod-server.sh", "H3"))
    story.append(Table([[x] for x in code("""#!/bin/bash
apt-get update -qq
apt-get install -y openssh-server ufw

# Firewall : SSH uniquement depuis le bastion
ufw --force enable
ufw allow from 192.168.30.10 to any port 22 comment "SSH depuis bastion"
ufw default deny incoming
ufw default allow outgoing

# Créer les comptes utilisateurs cibles
useradd -m -s /bin/bash alice
useradd -m -s /bin/bash deploy

systemctl restart ssh
echo "✅ Serveur de production configuré" """)],
        colWidths=[14.5*cm],
        style=TableStyle([
            ("BACKGROUND",(0,0),(-1,-1), C_CODE_BG),
            ("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),
            ("LEFTPADDING",(0,0),(-1,-1),10),("ROUNDEDCORNERS",[4]),
        ])))
    story.append(PageBreak())

    story.append(p("8.4 — Démarrage et tests de connectivité", "H2"))
    story.append(p("Commandes de démarrage :"))
    story.append(sp(4))
    story.append(Table([[x] for x in code("""# Se placer dans le dossier du projet
cd bastion-lab/

# Démarrer toutes les VMs (première fois : 10-15 min)
vagrant up

# Vérifier l'état de toutes les VMs
vagrant status

# Se connecter à une VM
vagrant ssh bastion
vagrant ssh poste-admin""")],
        colWidths=[14.5*cm],
        style=TableStyle([
            ("BACKGROUND",(0,0),(-1,-1), C_CODE_BG),
            ("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),
            ("LEFTPADDING",(0,0),(-1,-1),10),("ROUNDEDCORNERS",[4]),
        ])))
    story.append(sp(10))

    story.append(p("Tests d'isolation réseau (depuis poste-admin) :", "H3"))
    test_rows = [
        ["ping 192.168.10.20", "poste-admin", "Joindre le bastion", "DOIT réussir", C_GREEN_L],
        ["ssh vagrant@192.168.10.20", "poste-admin", "SSH vers bastion", "DOIT réussir", C_GREEN_L],
        ["ping 192.168.30.20", "poste-admin", "Joindre web-prod directement", "DOIT ÉCHOUER", C_RED_L],
        ["ssh vagrant@192.168.30.20", "poste-admin", "SSH direct web-prod", "DOIT ÉCHOUER", C_RED_L],
        ["ping 192.168.20.20", "bastion", "Joindre ldap-server", "DOIT réussir", C_GREEN_L],
        ["ping 192.168.30.20", "bastion", "Joindre web-prod", "DOIT réussir", C_GREEN_L],
    ]
    data = [[Paragraph(h, S["TableHeader"]) for h in ["Commande", "Depuis", "Test", "Résultat attendu"]]]
    for cmd, src, test, result, bg in test_rows:
        fg = C_GREEN if "réussir" in result else C_RED
        data.append([
            Paragraph(cmd, ParagraphStyle("c", fontName="Courier", fontSize=8.5, textColor=C_PRIMARY, leading=12)),
            Paragraph(src, S["TableCell"]),
            Paragraph(test, S["TableCell"]),
            Paragraph(f"<b>{result}</b>", ParagraphStyle("r", fontName="Helvetica-Bold", fontSize=9, textColor=fg)),
        ])
    t = Table(data, colWidths=[4.5*cm, 2.5*cm, 4*cm, 3.5*cm],
        style=TableStyle([
            ("BACKGROUND",(0,0),(-1,0), C_ACCENT),
            ("ROWBACKGROUNDS",(0,1),(-1,-1),[C_GREEN_L, C_GREEN_L, C_RED_L, C_RED_L, C_GREEN_L, C_GREEN_L]),
            ("BOX",(0,0),(-1,-1),0.5, C_GRAY),
            ("INNERGRID",(0,0),(-1,-1),0.3, colors.HexColor("#d1d5db")),
            ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
            ("TOPPADDING",(0,0),(-1,-1),5),
            ("BOTTOMPADDING",(0,0),(-1,-1),5),
            ("LEFTPADDING",(0,0),(-1,-1),8),
        ]))
    story.append(t)
    story.append(sp(10))

    story.append(p("8.5 — Configuration du ProxyJump SSH", "H2"))
    story.append(p("""Le ProxyJump est la fonctionnalité SSH qui permet de traverser automatiquement 
    le bastion pour atteindre les serveurs de production, sans commande intermédiaire. 
    Édite le fichier <b>~/.ssh/config</b> sur ta machine hôte :"""))
    story.append(sp(4))
    story.append(Table([[x] for x in code("""# ~/.ssh/config (sur ta machine HÔTE)

Host bastion
    HostName 192.168.10.20
    User vagrant
    Port 22
    IdentityFile ~/.vagrant.d/insecure_private_key

Host web-prod
    HostName 192.168.30.20
    User vagrant
    ProxyJump bastion          # ← passe automatiquement par le bastion

Host db-prod
    HostName 192.168.30.30
    User vagrant
    ProxyJump bastion

Host ldap-server
    HostName 192.168.20.20
    User vagrant
    ProxyJump bastion""")],
        colWidths=[14.5*cm],
        style=TableStyle([
            ("BACKGROUND",(0,0),(-1,-1), C_CODE_BG),
            ("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),
            ("LEFTPADDING",(0,0),(-1,-1),10),("ROUNDEDCORNERS",[4]),
        ])))
    story.append(sp(8))
    story.append(p("Test final depuis ta machine hôte :"))
    story.append(sp(4))
    story.append(Table([[x] for x in code("""# Connexion directe à web-prod (passe automatiquement par le bastion)
ssh web-prod
# → SSH se connecte d'abord à bastion (192.168.10.20),
#   puis rebondit automatiquement vers web-prod (192.168.30.20)

# Copier un fichier via bastion vers web-prod
scp monscript.sh web-prod:/tmp/

# Ouvrir un tunnel port-forwarding via bastion
ssh -L 8080:web-prod:80 bastion""")],
        colWidths=[14.5*cm],
        style=TableStyle([
            ("BACKGROUND",(0,0),(-1,-1), C_CODE_BG),
            ("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),
            ("LEFTPADDING",(0,0),(-1,-1),10),("ROUNDEDCORNERS",[4]),
        ])))
    story.append(sp(8))

    story.append(p("Récapitulatif planning Phase 1", "H2"))
    planning_rows = [
        ["Jour 1 matin", "Installer VirtualBox + Vagrant sur la machine hôte. Créer le dossier projet et le Vagrantfile."],
        ["Jour 1 après-midi", "Écrire les 4 scripts de provisionnement. Lancer vagrant up et corriger les erreurs éventuelles."],
        ["Jour 2 matin", "Tester tous les flux réseau (isolation vérifiée). Configurer ~/.ssh/config et ProxyJump."],
        ["Jour 2 après-midi", "Documenter l'architecture (schéma + tableau des flux). Préparer la Phase 2 (CA SSH)."],
    ]
    story.append(make_table(
        ["Créneau", "Tâches"],
        planning_rows,
        [3.5*cm, 11*cm]
    ))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 9 — PLAN DE PRÉSENTATION
    # ══════════════════════════════════════════════════════════════════════════
    story.append(section_header("9", "Plan de présentation"))
    story.append(sp(10))

    story.append(p("""Ce plan est conçu pour une présentation de <b>20 à 30 minutes</b> suivie de 
    questions. L'objectif est de montrer à la fois la compréhension théorique et la maîtrise 
    pratique du sujet."""))
    story.append(sp(8))

    slides = [
        ("Slide 1–2", "Introduction et contexte (3 min)",
         "Problème posé : gestion SSH classique et ses limites. "
         "Solution proposée : le bastion comme point d'entrée unique. "
         "Annonce du plan."),
        ("Slide 3–5", "Architecture technique (5 min)",
         "Schéma des 3 zones réseau avec les 5 VMs. "
         "Tableau des flux réseau autorisés et interdits. "
         "Rôle de chaque composant."),
        ("Slide 6–8", "Les certificats SSH éphémères (5 min)",
         "Différence clé SSH vs certificat signé. "
         "Démonstration : génération CA, signature, connexion par certificat. "
         "Avantage : expiration automatique, révocation centralisée."),
        ("Slide 9–11", "Intégration LDAP et politique RBAC (5 min)",
         "Structure de l'annuaire OpenLDAP. "
         "Tableau RBAC : groupes, serveurs accessibles, droits. "
         "Démonstration : connexion avec différents profils utilisateurs."),
        ("Slide 12–14", "Enregistrement et audit des sessions (5 min)",
         "Architecture de l'enregistrement avec Teleport/asciinema. "
         "Démonstration de rejeu d'une session enregistrée. "
         "Format des logs et informations capturées."),
        ("Slide 15–16", "Scénario d'investigation post-incident (5 min)",
         "Simulation : un admin exécute rm -rf sur le mauvais serveur. "
         "Investigation : identification de l'utilisateur, heure, commandes. "
         "Valeur probante des enregistrements pour un audit."),
        ("Slide 17", "Conclusion et perspectives (2 min)",
         "Récapitulatif des livrables produits. "
         "Extensions possibles : MFA hardware, intégration SIEM. "
         "Questions et démonstration libre."),
    ]

    for slide, title, content in slides:
        data = [[
            Paragraph(slide, ParagraphStyle("sl", fontName="Helvetica-Bold",
                fontSize=9, textColor=C_WHITE, alignment=TA_CENTER)),
            Paragraph(f"<b>{title}</b><br/>{content}",
                ParagraphStyle("sc", fontName="Helvetica", fontSize=10,
                    textColor=C_PRIMARY, leading=14)),
        ]]
        t = Table(data, colWidths=[2.5*cm, 12*cm],
            style=TableStyle([
                ("BACKGROUND",(0,0),(0,0), C_BLUE),
                ("BACKGROUND",(1,0),(1,0), C_GRAY_L),
                ("BOX",(0,0),(-1,-1),0.5, C_BLUE),
                ("VALIGN",(0,0),(-1,-1),"MIDDLE"),
                ("TOPPADDING",(0,0),(-1,-1),10),
                ("BOTTOMPADDING",(0,0),(-1,-1),10),
                ("LEFTPADDING",(0,0),(-1,-1),10),
                ("RIGHTPADDING",(0,0),(-1,-1),10),
            ]))
        story.append(t)
        story.append(sp(5))

    story.append(sp(10))
    story.append(info_box(
        "Conseils pour la démonstration live",
        [
            p("Prépare des <b>snapshots</b> Vagrant à chaque étape clé — si quelque chose plante, tu peux restaurer en 30 secondes."),
            p("Avoir un <b>plan B</b> : des captures d'écran ou une vidéo de la démo au cas où la démo live échoue."),
            p("Montrer les <b>commandes en temps réel</b> dans deux terminaux côte à côte : un pour le poste admin, un pour afficher les logs du bastion."),
        ],
        C_TEAL_L, C_TEAL
    ))

    # ── Build ─────────────────────────────────────────────────────────────────
    first_page_done = [False]

    def page_cb(canvas, doc):
        if doc.page == 1:
            on_cover(canvas, doc)
        else:
            on_page(canvas, doc)

    doc.build(story, onFirstPage=page_cb, onLaterPages=page_cb)
    print("PDF généré avec succès !")

build()