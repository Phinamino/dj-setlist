import argparse
import sys
from typing import Dict, Any

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.columns import Columns
from rich.progress import BarColumn, Progress, TextColumn
from rich.status import Status
from rich.box import ROUNDED, HEAVY

from .core import SongAnalyzerManager

def format_duration(ms: int) -> str:
    """Helper to convert milliseconds to mm:ss format."""
    if not ms:
        return "Unknown"
    seconds = int((ms / 1000) % 60)
    minutes = int((ms / (1000 * 60)) % 60)
    return f"{minutes}:{seconds:02d}"

def render_mood_bars(moods: Dict[str, float], console: Console) -> Table:
    """Renders a nice table of progress bars for moods."""
    table = Table(show_header=False, box=None, padding=(0, 1))
    
    # Sort moods by score descending
    sorted_moods = sorted(moods.items(), key=lambda x: x[1], reverse=True)
    
    for mood, val in sorted_moods:
        percent = int(val * 100)
        # Select color based on mood type
        color = "green"
        if mood == "happy":
            color = "yellow"
        elif mood == "sad":
            color = "blue"
        elif mood == "aggressive":
            color = "red"
        elif mood == "relaxed":
            color = "cyan"
        elif mood == "party":
            color = "magenta"
        elif mood == "electronic":
            color = "deep_pink3"
        elif mood == "acoustic":
            color = "orange3"
            
        bar_len = int(percent / 10)
        bar = "█" * bar_len + "░" * (10 - bar_len)
        table.add_row(
            f"[bold {color}]{mood.capitalize():<12}[/]",
            f"[{color}]{bar}[/]",
            f"[bold]{percent}%[/]"
        )
    return table

def render_cli_report(res: Dict[str, Any], console: Console):
    """
    Renders a stunning CLI report of the song analysis using rich.
    """
    title = res.get("title", "Unknown")
    artist = res.get("artist", "Unknown")
    
    console.print()
    console.print(Panel(
        f"[bold white]SONG ANALYSIS REPORT[/]\n[bold magenta font]🎵 {title}[/] [dim]by[/] [bold cyan]{artist}[/]",
        box=HEAVY,
        border_style="magenta",
        expand=False,
        padding=(1, 4)
    ))
    
    # Left column: Core Metadata and Musical Keys
    meta_table = Table(show_header=False, box=None, padding=(0, 2))
    meta_table.add_row("[bold cyan]Album:[/]", res.get("album", "Unknown"))
    meta_table.add_row("[bold cyan]Release Date:[/]", str(res.get("release_date", "Unknown"))[:10])
    meta_table.add_row("[bold cyan]Duration:[/]", format_duration(res.get("duration_ms", 0)))
    
    popularity = res.get("popularity")
    pop_str = f"[bold green]{popularity}/100[/]" if popularity is not None else "[dim]Not Configured (Spotify)[/]"
    meta_table.add_row("[bold cyan]Popularity:[/]", pop_str)
    
    genres = res.get("genres", [])
    genres_str = ", ".join(genres[:5]) if genres else "Unknown"
    meta_table.add_row("[bold cyan]Genres:[/]", genres_str)
    
    tags = res.get("tags", [])
    tags_str = ", ".join(tags[:6]) if tags else "None"
    meta_table.add_row("[bold cyan]Tags:[/]", f"[dim]{tags_str}[/]")

    # BPM and Key Panel
    key_val = res.get("key")
    scale_val = res.get("scale")
    camelot_val = res.get("camelot")
    bpm_val = res.get("bpm")
    
    key_str = f"[bold yellow]{key_val} {scale_val.capitalize()}[/]" if key_val else "[dim]Unknown[/]"
    bpm_str = f"[bold green]{bpm_val} BPM[/]" if bpm_val else "[dim]Unknown[/]"
    camelot_str = f"[bold reverse magenta]  {camelot_val}  [/]" if camelot_val else "[dim]Unknown[/]"
    
    key_bpm_table = Table(show_header=False, box=None, padding=(0, 1))
    key_bpm_table.add_row("[bold]Key / Scale:[/]", key_str)
    key_bpm_table.add_row("[bold]Tempo (BPM):[/]", bpm_str)
    key_bpm_table.add_row("[bold]Camelot Code:[/]", camelot_str)
    
    key_bpm_panel = Panel(
        key_bpm_table, 
        title="[bold magenta]Acoustic & Key Analysis[/]", 
        box=ROUNDED, 
        border_style="magenta",
        expand=True
    )
    
    # Combine Left Column
    left_panel_content = Table(show_header=False, box=None, padding=(1, 0))
    left_panel_content.add_row(meta_table)
    left_panel_content.add_row(key_bpm_panel)
    
    left_panel = Panel(
        left_panel_content,
        title="[bold cyan]Metadata & Core Features[/]",
        box=ROUNDED,
        border_style="cyan",
        expand=True
    )

    # Right column: Moods and Vibe
    right_panel = None
    moods = res.get("moods", {})
    danceability = res.get("danceability")
    
    if moods or danceability is not None:
        right_content = Table(show_header=False, box=None, padding=(0, 0))
        
        if danceability is not None:
            dance_percent = int(danceability * 100)
            dance_bar = "█" * int(dance_percent / 10) + "░" * (10 - int(dance_percent / 10))
            right_content.add_row("[bold yellow]Danceability[/]", f"[yellow]{dance_bar}[/]", f"[bold]{dance_percent}%[/]")
            right_content.add_row("", "", "")  # spacer
            
        if moods:
            right_content.add_row(render_mood_bars(moods, console), "", "")
            
        right_panel = Panel(
            right_content,
            title="[bold yellow]Acoustic Vibe (Mood Profile)[/]",
            box=ROUNDED,
            border_style="yellow",
            expand=True
        )
    else:
        right_panel = Panel(
            "[dim]Acoustic mood profiles are only available for tracks successfully matched in the AcousticBrainz database.[/]",
            title="[bold yellow]Acoustic Vibe (Mood Profile)[/]",
            box=ROUNDED,
            border_style="yellow",
            expand=True
        )

    # Render Left and Right side-by-side
    columns_table = Table(show_header=False, box=None, padding=(0, 2), expand=True)
    columns_table.add_column(ratio=1)
    columns_table.add_column(ratio=1)
    columns_table.add_row(left_panel, right_panel)
    console.print(columns_table)

    # Artist Bio Section
    bio_details = res.get("artist_details", {})
    bio_text = bio_details.get("bio", "").strip()
    if bio_text:
        # Truncate biography for visual neatness
        if len(bio_text) > 400:
            bio_text = bio_text[:397] + "..."
            
        bio_meta = []
        if bio_details.get("country"):
            bio_meta.append(f"[bold]Origin:[/] {bio_details['country']}")
        if bio_details.get("formed_year"):
            active = f"{bio_details['formed_year']} - present"
            if bio_details.get("disbanded_year"):
                active = f"{bio_details['formed_year']} - {bio_details['disbanded_year']}"
            bio_meta.append(f"[bold]Active:[/] {active}")
            
        bio_header = " | ".join(bio_meta)
        bio_panel = Panel(
            f"[dim]{bio_header}[/]\n\n{bio_text}",
            title=f"[bold green]Artist Biography: {artist}[/]",
            box=ROUNDED,
            border_style="green",
            expand=True
        )
        console.print(bio_panel)

    # Harmonic Transition Guidelines
    transitions = res.get("transitions", {})
    if transitions:
        trans_table = Table(show_header=True, box=ROUNDED, border_style="magenta")
        trans_table.add_column("[bold cyan]Transition Type[/]", style="bold")
        trans_table.add_column("[bold cyan]Compatible Keys[/]", justify="center")
        trans_table.add_column("[bold cyan]Harmonic Transition Guidance[/]")
        
        same = ", ".join([f"[bold reverse green]  {k}  [/]" for k in transitions.get("same_key", [])])
        relative = ", ".join([f"[bold reverse yellow]  {k}  [/]" for k in transitions.get("relative_key", [])])
        adjacent = ", ".join([f"[bold reverse cyan]  {k}  [/]" for k in transitions.get("adjacent_keys", [])])
        boost = ", ".join([f"[bold reverse red]  {k}  [/]" for k in transitions.get("energy_boost", [])])
        
        trans_table.add_row("Same Key (Perfect Mix)", same, "Identical key and scale. Smoothest, completely transparent transition.")
        trans_table.add_row("Relative Key (Mood Shift)", relative, "Switches major/minor scale while keeping relative notes (e.g. A minor <-> C major).")
        trans_table.add_row("Adjacent Keys (Energy Drift)", adjacent, "Changes circle of fifths position by 1. Standard drift mixing; introduces 1 new note.")
        trans_table.add_row("Energy Boost (+2 steps)", boost, "Whole-tone shift upwards. Creates a noticeable, exciting energy lift in the mix.")
        
        console.print(Panel(
            trans_table,
            title="[bold magenta]Harmonic Transition Guidelines (DJ Mixing Compatibility)[/]",
            box=ROUNDED,
            border_style="magenta"
        ))

    # Sources Footnote
    sources_str = ", ".join(res.get("sources_queried", []))
    console.print(f"[dim]Data compiled from APIs: {sources_str}[/]")
    
    # Print warnings for unconfigured APIs
    errors = res.get("errors", {})
    skipped_apis = []
    for api, err in errors.items():
        if "not configured" in err or "Skipped" in err:
            skipped_apis.append(api.replace("_lookup", "").replace("_artist", "").replace("_track", ""))
    
    if skipped_apis:
        console.print(f"[dim yellow]⚠️  Note: Some details were skipped because the credentials for {', '.join(set(skipped_apis))} are not configured in your .env file.[/]")

def main():
    parser = argparse.ArgumentParser(description="Song Search & Analysis tool using free APIs.")
    parser.add_argument("--title", "-t", required=True, help="Title of the song to search.")
    parser.add_argument("--artist", "-a", required=True, help="Artist name of the song.")
    args = parser.parse_args()

    console = Console()
    
    # Instantiate coordinator manager
    manager = SongAnalyzerManager()
    
    # Query with a nice status spinner
    with console.status(f"[bold magenta]Searching and analyzing '[cyan]{args.title}[/]' by [cyan]{args.artist}[/] across music APIs...[/]", spinner="dots"):
        result = manager.analyze(args.title, args.artist)
        
    render_cli_report(result, console)

if __name__ == "__main__":
    main()
