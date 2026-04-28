import flet as ft
import sqlite3
from datetime import datetime



def main(page: ft.Page):
    page.title = "Gestion de Stock"
    page.theme_mode = "dark"
    page.scroll = "adaptive"
    page.padding = 20
    

    def afficher_ecran_verrouillage():
        page.controls.clear()
        page.add(
            ft.Column([
                ft.Icon(ft.Icons.LOCK_PERSON, size=100, color="blue"),
                ft.Text("APPLICATION VERROUILLÉE", size=25, weight="bold"),
                ft.Text("Veuillez entrer la clé d'accès pour continuer.", color="white70"),
                ft.Divider(height=20, color="transparent"),
                champ_cle,
                ft.ElevatedButton("ACTIVER L'ACCÈS", on_click=verifier_cle_acces, bgcolor="blue", color="white"),
                ft.Text("Contacter le développeur : +225 01 52 38 35 98", size=12, italic=True)
            ], alignment="center", horizontal_alignment="center")
        )
        page.update()

    # --- SYSTÈME DE SÉCURITÉ PAR CLÉ UNIQUE ---
    def verifier_cle_acces(e):
        if champ_cle.value == "danny194300":
            # Si le code est bon, on efface tout et on affiche l'appli
            page.controls.clear()
            construire_interface_principale()
        else:
            champ_cle.error_text = "Accès refusé ! Contacter le développeur"
            page.update()

    # Champ pour taper le code
    champ_cle = ft.TextField(
        label="Clé d'activation", 
        password=True, 
        can_reveal_password=True,
        width=300
    )


   # --- FONCTION À PROPOS CORRIGÉE ---
    def afficher_a_propos(e):
        def fermer_dlg(e):
            dlg.open = False
            page.update()

        dlg = ft.AlertDialog(
            title=ft.Row([
                ft.Icon(ft.Icons.INFO_OUTLINE, color="blue"),
                ft.Text("À Propos")
            ], spacing=10),
            content=ft.Column([
                ft.Text("Développé par : Y.K Emmanuel", weight="bold"),
                ft.Text("Contact : +225 01 52 38 35 98"),
                ft.Text("WhatsApp : +225 05 65 37 34 71"),
                ft.Text("Gmail [ke2522166@gmail.com]"),
                ft.Text("Version : 1.0.0"),
                ft.Text("© 2026 - Tous droits réservés", size=12, italic=True),
            ], tight=True, spacing=10),
            actions=[
                ft.TextButton("Fermer", on_click=fermer_dlg)
            ],
        )

        # On ajoute le dialogue à l'overlay pour être sûr qu'il s'affiche
        page.overlay.append(dlg)
        dlg.open = True
        page.update()


    # --- BASE DE DONNÉES ---
    def get_db():
        return sqlite3.connect("boissons_pro.db", check_same_thread=False)

    db = get_db()
    db.execute("""
        CREATE TABLE IF NOT EXISTS stock (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT, 
            categorie TEXT, 
            qte INTEGER, 
            qte_initiale INTEGER, 
            prix_vente REAL, 
            prix_achat REAL
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS ventes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT, 
            qte INTEGER, 
            total_vente REAL, 
            total_achat REAL, 
            date TEXT, 
            archive INTEGER DEFAULT 0
        )
    """)
    db.commit()
    db.close()

    # --- FONCTIONS UTILITAIRES ---
    def on_focus_num(e):
        if e.control.value == "0":
            e.control.value = ""
            page.update()

    def on_blur_num(e):
        if e.control.value == "":
            e.control.value = "0"
            page.update()

    # --- INTERFACE ---
    nom_in = ft.TextField(label="Nom Boisson", expand=2)
    cat_in = ft.TextField(label="Catégorie", expand=1)
    qte_in = ft.TextField(label="Qté", value="0", expand=1, on_focus=on_focus_num, on_blur=on_blur_num)
    p_achat_in = ft.TextField(label="Prix Achat", value="0", expand=1, on_focus=on_focus_num, on_blur=on_blur_num)
    p_vente_in = ft.TextField(label="Prix Vente", value="0", expand=1, on_focus=on_focus_num, on_blur=on_blur_num)
    search_in = ft.TextField(label="Rechercher...", prefix_icon=ft.Icons.SEARCH)

    liste_stock = ft.Column(spacing=10)
    liste_annulations = ft.Column(spacing=5)
    text_benefice = ft.Text("BÉNÉFICE: 0 CFA", size=18, color="blueaccent", weight="bold")
    text_vente_totale = ft.Text("VENTE TOTALE: 0 CFA", size=22, color="greenaccent", weight="bold")
    btn_retour_rapide = ft.IconButton(icon=ft.Icons.UNDO, icon_color="red400", visible=False)
    
    def supprimer(id_p):
        conn = sqlite3.connect("boissons_pro.db")
        conn.execute("DELETE FROM stock WHERE id=?", (id_p,))
        conn.commit()
        conn.close()
        rafraichir_tout()

    # --- RAFRAICHIR ---
    def rafraichir_tout(e=None):
        liste_stock.controls.clear()
        db = get_db()
        cur = db.cursor()

        search_val = f"%{search_in.value}%"
        cur.execute("""
            SELECT id, nom, categorie, qte, qte_initiale, prix_vente, prix_achat 
            FROM stock WHERE nom LIKE ? ORDER BY categorie ASC
        """, (search_val,))
        rows = cur.fetchall()

        derniere_cat = ""
        paliers_gros = list(range(1, 201, 1))

        for row in rows:
            id_p, n, c, q, qi, pv, pa = row

            # --- MENUS DÉROULANTS CORRIGÉS ---
            menu_v = ft.PopupMenuButton(
                icon=ft.Icons.ARROW_DROP_DOWN_CIRCLE, icon_color="orange",
                items=[ft.PopupMenuItem(content=ft.Text(f"Vendre {v}"), 
                       on_click=lambda _, i=id_p, nm=n, vv=v, prv=pv, pra=pa: vendre(i, nm, vv, prv, pra)) for v in paliers_gros]
            )
            menu_r = ft.PopupMenuButton(
                icon=ft.Icons.ARROW_DROP_DOWN_CIRCLE, icon_color="green",
                items=[ft.PopupMenuItem(content=ft.Text(f"Recharger {v}"), 
                       on_click=lambda _, i=id_p, vv=v: modifier(i, vv)) for v in paliers_gros]
            )

            if str(c).upper() != derniere_cat:
                liste_stock.controls.append(ft.Text(str(c).upper(), color="orange", weight="bold"))
                derniere_cat = str(c).upper()

            liste_stock.controls.append(
                ft.Container(
                    bgcolor="#1e2130", padding=10, border_radius=10,
                    content=ft.Column([
                        ft.Row([
                            ft.Column([ft.Text(n.upper(), weight="bold", size=16),
                                       ft.Text(f"V: {pv} | A: {pa}", size=11, color="white70")], expand=True),
                            ft.Text(f"{q:g}/{qi:g}", size=20, weight="bold", color="red" if q < 5 else "green"),
                            ft.IconButton(icon=ft.Icons.DELETE, icon_color="red400", on_click=lambda _, i=id_p: supprimer(i)),
                        ]),
                        ft.Row([
                            # Section Vente
                            ft.Row([
                                ft.Text("VENDRE :", size=10, color="orange"),
                                ft.ElevatedButton("-1", bgcolor="orange", color="white", on_click=lambda _, i=id_p, nm=n, v=pv, a=pa: vendre(i, nm, 1, v, a)),
                                ft.ElevatedButton("-5", bgcolor="orange", color="white", on_click=lambda _, i=id_p, nm=n, v=pv, a=pa: vendre(i, nm, 2, v, a)),
                                ft.ElevatedButton("-12", bgcolor="orange", color="white", on_click=lambda _, i=id_p, nm=n, v=pv, a=pa: vendre(i, nm, 4, v, a)),
                                ft.ElevatedButton("-24", bgcolor="orange", color="white", on_click=lambda _, i=id_p, nm=n, v=pv, a=pa: vendre(i, nm, 8, v, a)),
                                
                                ft.ElevatedButton("DEMI (-6)", bgcolor="#e65100", color="white", on_click=lambda _, i=id_p, nm=n, v=pv, a=pa: vendre(i, nm, 12, v, a)),
                                ft.ElevatedButton("CASIER (-12)", bgcolor="#bf360c", color="white", on_click=lambda _, i=id_p, nm=n, v=pv, a=pa: vendre(i, nm, 24, v, a)),
                                menu_v,
                            ], spacing=5, scroll="always", expand=True),
                            
                            # Section Recharge
                            ft.Row([
                                ft.Text("RECHARGE :", size=10, color="green"),
                                ft.ElevatedButton("+1", bgcolor="green", color="white", on_click=lambda _, i=id_p: modifier(i, 1)),
                                ft.ElevatedButton("+5", bgcolor="green", color="white", on_click=lambda _, i=id_p: modifier(i, 5)),
                                ft.ElevatedButton("+10", bgcolor="green", color="white", on_click=lambda _, i=id_p: modifier(i, 10)),
                                ft.ElevatedButton("+12", bgcolor="green", color="white", on_click=lambda _, i=id_p: modifier(i, 12)),
                                ft.ElevatedButton("+24", bgcolor="green", color="white", on_click=lambda _, i=id_p: modifier(i, 24)),
                                menu_r,
                            ], spacing=5, scroll="always", expand=True),
                        ], alignment="spaceBetween")
                    ])
                )
            )

        # --- Dernières ventes / Annulations ---
        liste_annulations.controls.clear()
        cur.execute("SELECT id, nom, qte, total_vente, date FROM ventes WHERE archive=0 ORDER BY id DESC LIMIT 5")
        ventes = cur.fetchall()

        if ventes:
            # On récupère la toute dernière vente pour le bouton de retour rapide
            v_id, v_nom, v_qte, v_tot, v_date = ventes[0]
            btn_retour_rapide.visible = True
            btn_retour_rapide.on_click = lambda _: annuler_vente(v_id, v_nom, v_qte)
        else:
            btn_retour_rapide.visible = False

        for vid, vnm, vq, vtot, vdt in ventes:
            liste_annulations.controls.append(
                ft.Row([
                    ft.Text(f"{vnm} (x{vq:g}) - {vtot:,.0f} CFA", size=12, expand=True),
                    ft.IconButton(icon=ft.Icons.UNDO, icon_color="red400", on_click=lambda _, i=vid, n=vnm, q=vq: annuler_vente(i, n, q))
                ])
            )

        # --- Bénéfice et total (Correction règle prix achat) ---
        cur.execute("SELECT SUM(total_vente), SUM(total_achat) FROM ventes WHERE archive=0")
        res = cur.fetchone()
        vt, at = (res[0] or 0, res[1] or 0) if res else (0, 0)
        
        # Le bénéfice reste à 0 si le total d'achat est 0
        benef_calc = vt - at if at > 0 else 0
        
        text_vente_totale.value = f"VENTE TOTALE: {vt:,.0f} CFA"
        text_benefice.value = f"BÉNÉFICE: {benef_calc:,.0f} CFA"

        db.close()
        page.update()

    # --- FONCTIONS CRUD ---
    def vendre(id_p, nom, nb, pv, pa):
        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT qte FROM stock WHERE id=?", (id_p,))
        r = cur.fetchone()
        if r and r[0] >= nb:
            db.execute("UPDATE stock SET qte = qte - ? WHERE id=?", (nb, id_p))
            db.execute("INSERT INTO ventes (nom, qte, total_vente, total_achat, date, archive) VALUES (?, ?, ?, ?, ?, 0)",
                       (nom, nb, pv*nb, pa*nb, datetime.now().strftime("%H:%M:%S")))
            db.commit()
        db.close()
        rafraichir_tout()

    def vendre(id_p, nom, qte_v, pv, pa):
        db = get_db()
        ta = qte_v * pa if pa > 0 else 0
        db.execute("UPDATE stock SET qte = qte - ? WHERE id = ?", (qte_v, id_p))
        db.execute("INSERT INTO ventes (nom, qte, total_vente, total_achat, date) VALUES (?,?,?,?,?)",
                   (nom, qte_v, qte_v*pv, ta, datetime.now().strftime("%Y-%m-%d %H:%M")))
        db.commit(); db.close(); rafraichir_tout()

    def modifier(id_p, val):
        db = get_db()
        db.execute("UPDATE stock SET qte = qte + ?, qte_initiale = qte_initiale + ? WHERE id=?", (val, val, id_p))
        db.commit()
        db.close()
        rafraichir_tout()

        


    def ajouter(e):
        if nom_in.value:
            db = get_db()
            db.execute("INSERT INTO stock (nom, categorie, qte, qte_initiale, prix_vente, prix_achat) VALUES (?,?,?,?,?,?)",
                       (nom_in.value, cat_in.value, float(qte_in.value or 0), float(qte_in.value or 0), float(p_vente_in.value or 0), float(p_achat_in.value or 0)))
            db.commit(); db.close()
            nom_in.value = ""; rafraichir_tout()
            
    
    def supprimer(id_p):
        db = get_db()
        db.execute("DELETE FROM stock WHERE id=?", (id_p,))
        db.commit()
        db.close()
        rafraichir_tout()
           
    #######################################################
   
    # --- REÇU FIN DE JOURNÉE DÉTAILLÉ ---
    def recu_fin_journee(e):
        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT nom, SUM(qte), SUM(total_vente) FROM ventes WHERE archive=0 GROUP BY nom")
        items = cur.fetchall()

        cur.execute("SELECT SUM(total_vente), SUM(total_achat) FROM ventes WHERE archive=0")
        bilan = cur.fetchone()
        db.close()

        if not items:
            page.snack_bar = ft.SnackBar(ft.Text("Aucune vente aujourd'hui."))
            page.snack_bar.open = True
            page.update()
            return

        vt = bilan[0] if bilan and bilan[0] else 0
        at = bilan[1] if bilan and bilan[1] else 0
        total_articles_global = sum(item[1] for item in items)
        
        date_now = datetime.now().strftime("%d/%m/%Y %H:%M")
        texte_recu = f"--- REÇU DE VENTE ({date_now}) ---\n\n"

        liste_ventes = ft.Column(scroll="auto", spacing=10)
        for nom, qte, total in items:
            prix_u = total / qte if qte != 0 else 0
            texte_recu += f"{nom.upper()} : {qte} x {prix_u:,.0f} = {total:,.0f} CFA\n"
            
            liste_ventes.controls.append(
                ft.Column([
                    ft.Text(f"{nom.upper()}", weight="bold", size=15, color="orange"),
                    ft.Text(f"   Qté: {qte} | P.U: {prix_u:,.0f} CFA | Total: {total:,.0f} CFA", size=14),
                    ft.Divider(height=1, color="white10")
                ], spacing=2)
            )
        
        texte_recu += f"\nTOTAL ARTICLES : {total_articles_global}"
        texte_recu += f"\nVENTE TOTALE   : {vt:,.0f} CFA"
        texte_recu += f"\nBÉNÉFICE       : {vt-at:,.0f} CFA"

        def enregistrer_le_recu(e_btn):
            try:
                nom_f = f"Recu_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                with open(nom_f, "w", encoding="utf-8") as f:
                    f.write(texte_recu)
                
                e_btn.control.text = "REÇU ENREGISTRÉ ✅"
                e_btn.control.bgcolor = "blue900"
                e_btn.control.disabled = True
                
                # --- MESSAGE DE SUCCÈS ---
                page.snack_bar = ft.SnackBar(
                    ft.Text("Réçu Enregistrer avec succès"), 
                    bgcolor="green800"
                )
                page.snack_bar.open = True
            except Exception as err:
                page.snack_bar = ft.SnackBar(ft.Text(f"Erreur : {err}"), bgcolor="red")
                page.snack_bar.open = True
            page.update()

        def valider_archivage(e):
            db = get_db()
            db.execute("UPDATE ventes SET archive=1 WHERE archive=0")
            db.commit()
            db.close()
            dlg.open = False
            page.update()
            if "rafraichir_tout" in locals() or "rafraichir_tout" in globals():
                rafraichir_tout()

        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text("BILAN DE FIN DE JOURNÉE"),
            content=ft.Container(
                width=450, height=500,
                content=ft.Column([
                    ft.Text("DÉTAILS DES VENTES :", size=12, color="white70"),
                    liste_ventes,
                    ft.Divider(),
                    ft.Row([ft.Text("TOTAL ARTICLES:"), ft.Text(f"{total_articles_global}", weight="bold", color="orange")], alignment="spaceBetween"),
                    ft.Row([ft.Text("VENTE TOTALE:"), ft.Text(f"{vt:,.0f} CFA", weight="bold", color="greenaccent")], alignment="spaceBetween"),
                    ft.Row([ft.Text("BÉNÉFICE:"), ft.Text(f"{vt-at:,.0f} CFA", weight="bold", color="blueaccent")], alignment="spaceBetween"),
                ], scroll="auto")
            ),
            actions=[
                ft.TextButton("RETOUR", on_click=lambda _: (setattr(dlg, "open", False), page.update())),
                ft.ElevatedButton("ENREGISTRER LE REÇU", icon=ft.Icons.SAVE, bgcolor="blue700", color="white", on_click=enregistrer_le_recu),
                ft.ElevatedButton("VALIDER & (Fermer)", icon=ft.Icons.CHECK, bgcolor="red", color="white", on_click=valider_archivage)
            ],
            actions_alignment="end"
        )
        page.overlay.append(dlg)
        dlg.open = True
        page.update()

    # --- 2. CRÉER LE BOUTON DANS L'INTERFACE APRÈS LA DÉFINITION ---
    
    #####################################

    search_in.on_change = lambda e: rafraichir_tout()

    def ajouter_produit(e):
        if not nom_in.value: return
        conn = get_db()
        conn.execute("""
            INSERT INTO stock (nom, categorie, qte, qte_initiale, prix_vente, prix_achat) 
            VALUES (?,?,?,?,?,?)""",
            (nom_in.value.upper(), cat_in.value.upper(), int(qte_in.value), 
             int(qte_in.value), float(p_vente_in.value), float(p_achat_in.value))
        )
        conn.commit()
        conn.close()
        # Vider les champs
        nom_in.value = ""; cat_in.value = ""; qte_in.value = "0"
        rafraichir_tout()

    #######################################################
    # --- 2. TON BLOC PAGE.ADD CORRIGÉ ---
    #######################################################
    page.add(
        # 1. EN-TÊTE AVEC TITRE ET ICÔNE À DROITE
        ft.Row([
            ft.Text("📦 GESTION DE MES BOISSONS", size=20, weight="bold", expand=True),
            ft.IconButton(
                icon=ft.Icons.INFO_OUTLINE, 
                icon_color="blue400", 
                on_click=afficher_a_propos
            ),
        ], alignment="spaceBetween"),

        ft.Divider(height=10),
        
        # 2. FORMULAIRE D'ENREGISTREMENT
        ft.Column([
            ft.Row([nom_in, cat_in]),
            ft.Row([qte_in, p_achat_in, p_vente_in]),
            ft.Row([
                ft.ElevatedButton(
                    "ENREGISTRER PRODUIT", 
                    bgcolor="blue", 
                    color="white", 
                    on_click=ajouter, # Vérifiez que votre fonction s'appelle 'ajouter' ou 'ajouter_produit'
                    width=300, 
                    height=45
                )
            ], alignment="center"),
        ], horizontal_alignment="center"),

        ft.Divider(),
        
        # 3. BARRE DE RECHERCHE ET LISTE DES PRODUITS
        search_in,
        liste_stock,
        
        ft.Divider(),
        
        # 4. STATISTIQUES (VENTES ET BÉNÉFICES)
        ft.Row([text_vente_totale, btn_retour_rapide], alignment="spaceBetween"),
        text_benefice,
        
        ft.Text("Dernières ventes (Annulation possible) :", size=12, color="white70"),
        liste_annulations,
        
        # 5. BOUTON DE CLÔTURE JOURNALIÈRE
        ft.Row([
            ft.ElevatedButton(
                "FIN DE JOURNÉE (REÇU DÉTAILLÉ)", 
                bgcolor="red", 
                color="white", 
                on_click=recu_fin_journee, 
                width=400,
                height=50
            )
        ], alignment="center"),
    )

    # --- LANCEMENT CRUCIAL DES SYSTÈMES ---
    rafraichir_tout()   # Charge les boissons de la base de données
   if __name__ == "__main__":
    ft.app(
        target=main,
        view=None, # Important pour Render
        port=int(os.getenv("PORT", 8502)) # Utilise le port fourni par Render
    )