"""
OzZoo Enclosure View Frame
Enclosure management with cleaning and animal assignment.
"""

from __future__ import annotations
import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from ..app import OzZooApp
    from ...models.enclosure import Enclosure


class EnclosureViewFrame(tk.Frame):
    """
    Enclosure management frame.
    
    Features:
    - Grid of enclosure cards with status
    - Detail view showing animals in enclosure
    - Clean enclosure button
    - Cleanliness progress bar
    - Capacity indicator
    """
    
    def __init__(self, parent: tk.Frame, app: OzZooApp):
        """
        Initialise the enclosure management frame.

        Args:
            parent: Parent container widget.
            app: Shared application controller.
        """
        super().__init__(parent, bg=app.COLOURS["background"])
        self._app = app
        self._zoo = app.zoo
        self._selected_enclosure: Optional[Enclosure] = None
        self._max_content_width = 1024
        self._root_content: Optional[tk.Frame] = None
        self._setup_ui()
    
    def _setup_ui(self) -> None:
        """Build the enclosure view UI."""
        if not self._zoo:
            self._show_no_zoo_message()
            return

        self._root_content = tk.Frame(self, bg=self._app.COLOURS["background"])
        self._root_content.place(x=0, y=0, width=1, relheight=1)
        self.bind("<Configure>", self._recenter_root_content, add="+")
        self.bind("<Map>", self._on_map, add="+")
        self.after_idle(self._recenter_root_content)
        
        # Header
        header = tk.Label(
            self._root_content,
            text="🏕️ Enclosure Management",
            bg=self._app.COLOURS["background"],
            fg=self._app.COLOURS["text"],
            font=("Segoe UI", 24, "bold")
        )
        header.pack(anchor="w", pady=(0, 10))
        
        # Main container
        main_container = tk.Frame(self._root_content, bg=self._app.COLOURS["background"])
        main_container.pack(fill="both", expand=True)
        
        # Left - Enclosure grid
        self._create_enclosure_grid(main_container)
        
        # Right - Detail panel
        self._create_detail_panel(main_container)

    def _recenter_root_content(self, event: tk.Event | None = None) -> None:
        """Keep the root content centered and constrained in width."""
        if not self._root_content:
            return

        frame_width = event.width if event else self.winfo_width()
        if frame_width <= 1:
            return

        content_width = max(1, min(self._max_content_width, frame_width - 20))
        x_offset = max((frame_width - content_width) // 2, 0)
        self._root_content.place_configure(x=x_offset, y=0, width=content_width, relheight=1)

    def _on_map(self, event: tk.Event) -> None:
        """Recentre content when the frame is shown."""
        if event.widget is self:
            self.after_idle(self._recenter_root_content)
    
    def _show_no_zoo_message(self) -> None:
        """Display message when no zoo is loaded."""
        label = tk.Label(
            self,
            text="No zoo loaded.",
            bg=self._app.COLOURS["background"]
        )
        label.pack(expand=True)
    
    def _create_enclosure_grid(self, parent: tk.Frame) -> None:
        """Create the enclosure cards grid."""
        grid_frame = tk.Frame(parent, bg=self._app.COLOURS["card_bg"])
        grid_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Scrollable grid
        canvas = tk.Canvas(
            grid_frame,
            bg=self._app.COLOURS["card_bg"],
            highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(
            grid_frame,
            orient="vertical",
            command=canvas.yview
        )
        self._enclosures_frame = tk.Frame(canvas, bg=self._app.COLOURS["card_bg"])
        
        self._enclosures_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=self._enclosures_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y")
        
        self._refresh_enclosure_grid()
    
    def _refresh_enclosure_grid(self) -> None:
        """Refresh the enclosure grid."""
        for widget in self._enclosures_frame.winfo_children():
            widget.destroy()
        
        row, col = 0, 0
        for enclosure in self._zoo.enclosures.values():
            card = self._create_enclosure_card(enclosure)
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            col += 1
            if col >= 2:
                col = 0
                row += 1
    
    def _create_enclosure_card(self, enclosure: Enclosure) -> tk.Frame:
        """Create a card for an enclosure."""
        # Status icon based on cleanliness
        if enclosure.is_dirty:
            icon = "⚠️"
            border_colour = self._app.COLOURS["danger"]
        elif enclosure.cleanliness > 70:
            icon = "✨"
            border_colour = self._app.COLOURS["success"]
        else:
            icon = "🧹"
            border_colour = self._app.COLOURS["accent"]

        predation_risk, _ = self._zoo.get_enclosure_predation_status(enclosure.enclosure_id)
        if predation_risk >= self._zoo.PREDATION_HIGH_RISK_THRESHOLD:
            icon = "🚨"
            border_colour = self._app.COLOURS["danger"]
        elif predation_risk >= self._zoo.PREDATION_LOW_RISK_THRESHOLD:
            icon = "⚠️"
            border_colour = self._app.COLOURS["accent"]
        
        card = tk.Frame(
            self._enclosures_frame,
            bg=self._app.COLOURS["card_bg"],
            relief="raised",
            borderwidth=2,
            cursor="hand2"
        )
        
        # Colour strip at top
        strip = tk.Frame(card, bg=border_colour, height=5)
        strip.pack(fill="x")
        
        # Content area
        content = tk.Frame(card, bg=self._app.COLOURS["card_bg"])
        content.pack(fill="both", expand=True, padx=15, pady=10)
        
        # Enclosure name
        name_label = tk.Label(
            content,
            text=f"{icon} {enclosure.name}",
            bg=self._app.COLOURS["card_bg"],
            fg=self._app.COLOURS["text"],
            font=("Segoe UI", 12, "bold")
        )
        name_label.pack(anchor="w")
        
        # Habitat type
        type_label = tk.Label(
            content,
            text=enclosure.get_habitat_type().replace("_", " ").title(),
            bg=self._app.COLOURS["card_bg"],
            fg=self._app.COLOURS["secondary"],
            font=("Segoe UI", 9)
        )
        type_label.pack(anchor="w")
        
        # Capacity indicator
        capacity_label = tk.Label(
            content,
            text=f"Animals: {len(enclosure.animals)}/{enclosure.capacity}",
            bg=self._app.COLOURS["card_bg"],
            fg=self._app.COLOURS["text"],
            font=("Segoe UI", 10)
        )
        capacity_label.pack(anchor="w", pady=(5, 0))

        if predation_risk > 0:
            risk_colour = (
                self._app.COLOURS["danger"]
                if predation_risk >= self._zoo.PREDATION_HIGH_RISK_THRESHOLD
                else self._app.COLOURS["accent"]
            )
            tk.Label(
                content,
                text=f"Predation Chance: {predation_risk}%/day",
                bg=self._app.COLOURS["card_bg"],
                fg=risk_colour,
                font=("Segoe UI", 9, "bold"),
            ).pack(anchor="w", pady=(2, 0))
        
        # Cleanliness progress bar
        clean_frame = tk.Frame(content, bg=self._app.COLOURS["card_bg"])
        clean_frame.pack(fill="x", pady=(5, 0))
        
        tk.Label(
            clean_frame,
            text=f"Clean: {enclosure.cleanliness}%",
            bg=self._app.COLOURS["card_bg"],
            fg=self._app.COLOURS["text"],
            font=("Segoe UI", 9)
        ).pack(anchor="w")
        
        bar_bg = tk.Frame(
            clean_frame,
            bg=self._app.COLOURS["border"],
            height=8
        )
        bar_bg.pack(fill="x", pady=2)
        
        bar_fill = tk.Frame(bar_bg, bg=border_colour, height=8)
        bar_fill.place(relwidth=enclosure.cleanliness / 100, relheight=1)
        
        # Bind click event to all widgets
        for widget in [card, content, name_label, type_label, capacity_label]:
            widget.bind(
                "<Button-1>",
                lambda e, enc=enclosure: self._select_enclosure(enc)
            )
        
        return card
    
    def _create_detail_panel(self, parent: tk.Frame) -> None:
        """Create the detail panel on the right side."""
        self._detail_frame = tk.Frame(
            parent,
            bg=self._app.COLOURS["card_bg"],
            width=400
        )
        self._detail_frame.pack(side="right", fill="both", expand=True)
        self._detail_frame.pack_propagate(False)
        
        placeholder = tk.Label(
            self._detail_frame,
            text="Select an enclosure to view details",
            bg=self._app.COLOURS["card_bg"],
            fg=self._app.COLOURS["secondary"]
        )
        placeholder.pack(expand=True)
    
    def _select_enclosure(self, enclosure: Enclosure) -> None:
        """Select an enclosure and show its details."""
        self._selected_enclosure = enclosure
        self._show_enclosure_details(enclosure)
    
    def _show_enclosure_details(self, enclosure: Enclosure) -> None:
        """Display detailed information about the enclosure."""
        for widget in self._detail_frame.winfo_children():
            widget.destroy()
        
        # Header section
        header = tk.Frame(self._detail_frame, bg=self._app.COLOURS["primary"])
        header.pack(fill="x")
        
        tk.Label(
            header,
            text=f"🏕️ {enclosure.name}",
            bg=self._app.COLOURS["primary"],
            fg=self._app.COLOURS["text_light"],
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="w", padx=15, pady=10)
        
        tk.Label(
            header,
            text=enclosure.get_habitat_type().replace("_", " ").title(),
            bg=self._app.COLOURS["primary"],
            fg=self._app.COLOURS["text_light"],
            font=("Segoe UI", 12)
        ).pack(anchor="w", padx=15, pady=(0, 10))
        
        # Statistics section
        stats_frame = tk.Frame(self._detail_frame, bg=self._app.COLOURS["card_bg"])
        stats_frame.pack(fill="x", padx=15, pady=15)
        
        tk.Label(
            stats_frame,
            text=(
                f"Capacity: {len(enclosure.animals)}/{enclosure.capacity},"
                f" Cleanliness: {enclosure.cleanliness}%,"
                f" Barrier Level: {enclosure.barrier_level}/"
                f"{enclosure.MAX_BARRIER_LEVEL}"
            ),
            bg=self._app.COLOURS["card_bg"],
            font=("Segoe UI", 11)
        ).pack(anchor="w")
        
        tk.Label(
            stats_frame,
            text=f"Compatible: {', '.join(enclosure.get_compatible_species())}",
            bg=self._app.COLOURS["card_bg"],
            font=("Segoe UI", 10),
            wraplength=350
        ).pack(anchor="w", pady=(5, 0))

        predation_risk, predation_summary = self._zoo.get_enclosure_predation_status(
            enclosure.enclosure_id
        )
        if predation_summary:
            predation_colour = (
                self._app.COLOURS["danger"]
                if predation_risk >= self._zoo.PREDATION_HIGH_RISK_THRESHOLD
                else self._app.COLOURS["accent"]
            )
            tk.Label(
                stats_frame,
                text=f"Predation Chance: {predation_risk}%/day\n{predation_summary}",
                bg=self._app.COLOURS["card_bg"],
                fg=predation_colour,
                font=("Segoe UI", 10, "bold"),
                justify="left",
                wraplength=350,
            ).pack(anchor="w", pady=(6, 0))
        
        # Animals in enclosure section
        animals_frame = tk.LabelFrame(
            self._detail_frame,
            text="Animals",
            bg=self._app.COLOURS["card_bg"],
            font=("Segoe UI", 10, "bold")
        )
        animals_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        if enclosure.animals:
            for animal in enclosure.animals:
                # Health status indicator
                if animal.health > 50:
                    status = "🟢"
                elif animal.health > 20:
                    status = "🟡"
                else:
                    status = "🔴"
                
                tk.Label(
                    animals_frame,
                    text=f"{status} {animal.name} ({animal.species})",
                    bg=self._app.COLOURS["card_bg"],
                    font=("Segoe UI", 10)
                ).pack(anchor="w", padx=10, pady=2)
        else:
            tk.Label(
                animals_frame,
                text="No animals in this enclosure",
                bg=self._app.COLOURS["card_bg"],
                fg=self._app.COLOURS["secondary"]
            ).pack(pady=10)
        
        # Action buttons section
        actions_frame = tk.Frame(self._detail_frame, bg=self._app.COLOURS["card_bg"])
        actions_frame.pack(fill="x", padx=15, pady=15)

        relocation_frame = tk.Frame(self._detail_frame, bg=self._app.COLOURS["card_bg"])
        relocation_frame.pack(fill="x", padx=15, pady=15)
        
        clean_btn = tk.Button(
            actions_frame,
            text=f"🧹 Clean Enclosure (${self._zoo.CLEAN_ENCLOSURE_COST:,.0f})",
            command=lambda: self._clean_enclosure(enclosure),
            bg=self._app.COLOURS["secondary"],
            fg=self._app.COLOURS["text_light"],
            font=("Segoe UI", 11),
            relief=tk.FLAT,
            padx=20,
            pady=10
        )
        clean_btn.pack(side="left")

        reinforce_btn = tk.Button(
            actions_frame,
            text=f"🛡️ Reinforce Barrier (${self._zoo.BARRIER_UPGRADE_COST:,.0f})",
            command=lambda: self._on_reinforce_barrier(enclosure),
            bg=self._app.COLOURS["primary"],
            fg=self._app.COLOURS["text_light"],
            font=("Segoe UI", 11),
            relief=tk.FLAT,
            padx=20,
            pady=10,
        )
        reinforce_btn.pack(side="left", padx=(10, 0))

        relocate_btn = tk.Button(
            relocation_frame,
            text=f"🚚 Emergency Relocation (${self._zoo.EMERGENCY_RELOCATION_COST:,.0f})",
            command=lambda: self._on_emergency_relocation(enclosure),
            bg=self._app.COLOURS["accent"],
            fg=self._app.COLOURS["text_light"],
            font=("Segoe UI", 11),
            relief=tk.FLAT,
            padx=20,
            pady=10,
        )
        relocate_btn.pack(side="left")

        shop_animals_btn = tk.Button(
            relocation_frame,
            text="🛒 Buy Animals",
            command=self._open_shop_animals_tab,
            bg=self._app.COLOURS["primary"],
            fg=self._app.COLOURS["text_light"],
            font=("Segoe UI", 11),
            relief=tk.FLAT,
            padx=20,
            pady=10,
        )
        shop_animals_btn.pack(side="left", padx=(10, 0))
    
    def _clean_enclosure(self, enclosure: Enclosure) -> None:
        """Clean the selected enclosure."""
        success, message = self._zoo.clean_enclosure(enclosure.enclosure_id)
        if success:
            self._app.show_info("Clean Enclosure", message)
            self._app.update_header_info()
        else:
            self._app.show_warning("Clean Enclosure", message)
        self._refresh_enclosure_grid()
        self._show_enclosure_details(enclosure)

    def _on_reinforce_barrier(self, enclosure: Enclosure) -> None:
        """Upgrade enclosure barriers and refresh UI."""
        success, message = self._zoo.reinforce_enclosure_barrier(enclosure.enclosure_id)
        if success:
            self._app.show_info("Barrier Upgrade", message)
            self._app.update_header_info()
        else:
            self._app.show_warning("Barrier Upgrade", message)
        self._refresh_enclosure_grid()
        self._show_enclosure_details(enclosure)

    def _open_shop_animals_tab(self) -> None:
        """Open Shop frame directly on the Animals purchase tab."""
        self._app.show_frame("shop", initial_tab="animals")
        self._app.set_status("Opened Shop on Animals tab.")

    def _on_emergency_relocation(self, enclosure: Enclosure) -> None:
        """Open the emergency relocation flow for any living zoo animal."""
        living_animals = []
        for animal in self._zoo.animals.values():
            if not animal.is_alive:
                continue
            current_enclosure = self._zoo.get_enclosure_for_animal(animal)
            if current_enclosure is None:
                continue
            living_animals.append((animal, current_enclosure))

        if not living_animals:
            self._app.show_warning(
                "Emergency Relocation",
                "No living animals are currently available for relocation.",
            )
            return

        dialog = tk.Toplevel(self._app)
        dialog.title("Emergency Relocation")
        dialog.geometry("640x430")
        dialog.transient(self._app)
        dialog.grab_set()

        content = tk.Frame(dialog, bg=self._app.COLOURS["card_bg"])
        content.pack(fill="both", expand=True, padx=20, pady=20)

        tk.Label(
            content,
            text=f"Emergency Relocation (opened from {enclosure.name})",
            bg=self._app.COLOURS["card_bg"],
            fg=self._app.COLOURS["text"],
            font=("Segoe UI", 14, "bold"),
        ).pack(anchor="w", pady=(0, 12))

        tk.Label(
            content,
            text="Step 1: Select an animal from your zoo",
            bg=self._app.COLOURS["card_bg"],
            fg=self._app.COLOURS["text"],
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w")

        animals_sorted = sorted(living_animals, key=lambda item: item[0].name.lower())
        animal_names: list[str] = []
        animal_options: list[str] = []
        for animal, current in animals_sorted:
            animal_names.append(animal.name)
            animal_options.append(
                f"{animal.name} ({animal.species}) - currently in {current.name}"
            )

        animal_var = tk.StringVar()
        animal_combo = ttk.Combobox(
            content,
            textvariable=animal_var,
            values=animal_options,
            state="readonly",
            width=72,
        )
        animal_combo.pack(anchor="w", pady=(6, 14))

        tk.Label(
            content,
            text="Step 2: Choose an eligible destination enclosure",
            bg=self._app.COLOURS["card_bg"],
            fg=self._app.COLOURS["text"],
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w")

        destination_var = tk.StringVar()
        destination_combo = ttk.Combobox(
            content,
            textvariable=destination_var,
            values=[],
            state="disabled",
            width=72,
        )
        destination_combo.pack(anchor="w", pady=(6, 2))

        destination_hint = tk.Label(
            content,
            text="Select an animal to see eligible destination enclosures.",
            bg=self._app.COLOURS["card_bg"],
            fg=self._app.COLOURS["secondary"],
            font=("Segoe UI", 9),
        )
        destination_hint.pack(anchor="w", pady=(0, 16))

        destination_ids: list[str] = []
        confirm_btn: tk.Button

        def refresh_destination_options() -> None:
            destination_ids.clear()
            destination_combo.set("")

            selected_animal_idx = animal_combo.current()
            if selected_animal_idx < 0:
                destination_combo.configure(values=[], state="disabled")
                destination_hint.config(
                    text="Select an animal to see eligible destination enclosures.",
                    fg=self._app.COLOURS["secondary"],
                )
                confirm_btn.config(state=tk.DISABLED)
                return

            selected_animal_name = animal_names[selected_animal_idx]
            eligible_enclosures = self._zoo.get_eligible_relocation_destinations(
                selected_animal_name
            )
            if not eligible_enclosures:
                destination_combo.configure(values=[], state="disabled")
                destination_hint.config(
                    text="No eligible destination enclosures are available for this animal.",
                    fg=self._app.COLOURS["danger"],
                )
                confirm_btn.config(state=tk.DISABLED)
                return

            destination_options = [
                (
                    f"{dest.name} ({len(dest.animals)}/{dest.capacity}) - "
                    f"{dest.get_habitat_type().replace('_', ' ').title()}"
                )
                for dest in eligible_enclosures
            ]
            destination_ids.extend(dest.enclosure_id for dest in eligible_enclosures)
            destination_combo.configure(values=destination_options, state="readonly")
            destination_combo.current(0)
            destination_hint.config(
                text=f"{len(destination_options)} eligible destination(s) found.",
                fg=self._app.COLOURS["secondary"],
            )
            confirm_btn.config(state=tk.NORMAL)

        def do_relocation() -> None:
            selected_animal_idx = animal_combo.current()
            if selected_animal_idx < 0:
                self._app.show_warning(
                    "Emergency Relocation",
                    "Please select an animal to relocate.",
                )
                return

            selected_destination_idx = destination_combo.current()
            if selected_destination_idx < 0 or selected_destination_idx >= len(destination_ids):
                self._app.show_warning(
                    "Emergency Relocation",
                    "Please select a destination enclosure.",
                )
                return

            animal_name = animal_names[selected_animal_idx]
            destination_id = destination_ids[selected_destination_idx]
            destination = self._zoo.enclosures.get(destination_id)
            if destination is None:
                self._app.show_warning(
                    "Emergency Relocation",
                    "The selected destination enclosure is no longer available.",
                )
                refresh_destination_options()
                return

            confirmed = self._app.ask_yes_no(
                "Emergency Relocation",
                (
                    f"Step 3: Confirm relocation\n\n"
                    f"Move {animal_name} to {destination.name} for "
                    f"${self._zoo.EMERGENCY_RELOCATION_COST:,.0f}?"
                ),
            )
            if not confirmed:
                return

            success, message = self._zoo.emergency_relocate_animal(animal_name, destination_id)
            if success:
                self._app.show_info("Emergency Relocation", message)
                self._app.update_header_info()
                dialog.destroy()
                self._refresh_enclosure_grid()
                selected_enclosure = self._zoo.enclosures.get(enclosure.enclosure_id)
                if selected_enclosure is not None:
                    self._show_enclosure_details(selected_enclosure)
                return

            self._app.show_warning("Emergency Relocation", message)
            refresh_destination_options()

        button_row = tk.Frame(content, bg=self._app.COLOURS["card_bg"])
        button_row.pack(fill="x", pady=(8, 0))

        confirm_btn = tk.Button(
            button_row,
            text=f"Step 3: Confirm Relocation (${self._zoo.EMERGENCY_RELOCATION_COST:,.0f})",
            command=do_relocation,
            bg=self._app.COLOURS["accent"],
            fg=self._app.COLOURS["text_light"],
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT,
            padx=16,
            pady=10,
            state=tk.DISABLED,
        )
        confirm_btn.pack(side="left")

        tk.Button(
            button_row,
            text="Cancel",
            command=dialog.destroy,
            bg=self._app.COLOURS["secondary"],
            fg=self._app.COLOURS["text_light"],
            font=("Segoe UI", 10),
            relief=tk.FLAT,
            padx=14,
            pady=10,
        ).pack(side="left", padx=(10, 0))

        animal_combo.bind("<<ComboboxSelected>>", lambda _event: refresh_destination_options())
        animal_combo.current(0)
        refresh_destination_options()
