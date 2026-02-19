from mcp.server.fastmcp import FastMCP
import anki_connect_client
import youtube_client
import content_generator
import web_scraper
import pdf_processor
import security
import os
import json

# Initialize FastMCP server
mcp = FastMCP("Anki Master MCP")

# Initialize clients
anki = anki_connect_client.AnkiConnectClient()
yt = youtube_client.YouTubeClient()
gen = content_generator.generator
scraper = web_scraper.scraper
pdf = pdf_processor.processor
guard = security.guard

# --- Security Tools ---

@mcp.tool()
def set_sandbox_mode(enabled: bool) -> str:
    """Enable or disable Sandbox Mode (Safety Lock)."""
    return guard.set_sandbox_mode(enabled)

# --- Core Anki Tools ---

@mcp.tool()
def find_notes(query: str) -> str:
    """Search for notes in Anki using standard query syntax."""
    return str(anki.find_notes(query))

@mcp.tool()
def get_note_info(note_id: int) -> str:
    """Get detailed information about a specific note."""
    return str(anki.notes_info([note_id]))

@mcp.tool()
@guard.require_permission
def create_note(deck_name: str, model_name: str, fields: dict, tags: list[str] = None) -> str:
    """Create a new note in Anki.
    Protected by Sandbox Mode.
    """
    # Sanitize inputs
    sanitized_fields = {k: guard.sanitize_text(v) for k, v in fields.items()}
    return str(anki.add_note(deck_name, model_name, sanitized_fields, tags))

@mcp.tool()
@guard.require_permission
def update_note_fields(note_id: int, fields: dict) -> str:
    """Update fields of an existing note. Protected."""
    sanitized_fields = {k: guard.sanitize_text(v) for k, v in fields.items()}
    return str(anki.update_note_fields(note_id, sanitized_fields))

@mcp.tool()
def get_deck_structure() -> str:
    """Get the list of all deck names and IDs."""
    return str(anki.get_deck_names_and_ids())

@mcp.tool()
@guard.require_permission
def create_deck(deck_name: str) -> str:
    """Create a new deck. Protected."""
    return str(anki.create_deck(deck_name))

# --- Content Generation & Import Tools ---

@mcp.tool()
def lookup_word(word: str) -> str:
    """Get definition, translation, and audio for a word (No card creation)."""
    return str(gen.lookup_word(word))

@mcp.tool()
@guard.require_permission
def create_vocab_card(word: str, deck_name: str, model_name: str = "A1 de IA - Basic") -> str:
    """
    Automatically creates a vocab card for the given word.
    Fetches definition, audio, and example from API.
    """
    data = gen.lookup_word(word)
    if "error" in data:
        return f"Error: {data['error']}"
    
    # Map API data to Anki fields (Adjust based on your model's actual fields!)
    # Assuming standard fields: Front, Back, Audio, Example
    fields = {
        "Front": data['word'],
        "Back": f"{data['definition']}<br><i>{data['phonetic']}</i>",
        "Example": data['example'],
        "Audio": "" # We need to download audio if URL exists
    }

    # Handle Audio
    if data.get('audio'):
        # Download audio to temp file
        import requests
        try:
            audio_url = data['audio']
            ext = audio_url.split('.')[-1]
            filename = f"anki_gen_{word}.{ext}"
            # Let Anki download it directly via URL
            anki.store_media_file(filename, url=audio_url)
            fields["Audio"] = f"[sound:{filename}]"
        except Exception as e:
            fields["Audio"] = f"(Audio error: {e})"

    return str(anki.add_note(deck_name, model_name, fields, tags=["auto-gen"]))

@mcp.tool()
def scrape_webpage_vocab(url: str) -> str:
    """Extracts potential vocabulary from a webpage."""
    return str(scraper.scrape_vocab(url))

@mcp.tool()
@guard.require_permission
def import_pdf_text_to_deck(pdf_path: str, deck_name: str, model_name: str = "Basic") -> str:
    """
    Extracts text from PDF and creates cards (Experimental).
    Currently creates one card per page with text summarization (mock).
    Real implementation would need an LLM to process the text into QA.
    For now, it just returns the extracted text preview.
    """
    if not guard.validate_path(pdf_path):
        return "Error: Path not allowed in Sandbox Mode."
    
    text = pdf.extract_text(pdf_path)
    return f"Extracted {len(text)} chars. Use an LLM to process this text into cards:\n{text[:500]}..."

# --- Multimedia Tools ---

@mcp.tool()
@guard.require_permission
def import_media(source: str, filename: str = None) -> str:
    """Import media from local path or URL."""
    # Check permissions for local files
    if not source.startswith("http") and not guard.validate_path(source):
         return "Error: Path not allowed in Sandbox Mode."

    import base64
    if not filename:
        filename = os.path.basename(source)
    
    if os.path.exists(source):
        try:
            with open(source, "rb") as f:
                data = base64.b64encode(f.read()).decode('ascii')
            return str(anki.store_media_file(filename, data_base64=data))
        except Exception as e:
            return f"Error reading local file: {e}"
    elif source.startswith("http"):
         return str(anki.store_media_file(filename, url=source))
    
    return "Error: Source not found"

@mcp.tool()
def get_youtube_subtitles(url: str, lang: str = 'es') -> str:
    """Download subtitles from YouTube."""
    return str(yt.get_subtitles(url, lang))

@mcp.tool()
@guard.require_permission
def get_youtube_audio(url: str, start_time: str = None, duration: str = None) -> str:
    """Download and trim YouTube audio."""
    audio_path = yt.get_audio(url, start_time, duration)
    if not audio_path:
        return "Error downloading audio"
    
    filename = os.path.basename(audio_path)
    # Use delete_existing=False to prevent overwrites if name acts weird, but usually unique ID handles it.
    result = anki.store_media_file(filename, path=audio_path)
    return str(result)

# --- Model Management Tools ---

@mcp.tool()
def get_model_templates(model_name: str) -> str:
    """Get HTML/CSS templates."""
    templates = anki.get_model_templates(model_name)
    styling = anki.get_model_styling(model_name)
    return str({"templates": templates, "css": styling})

@mcp.tool()
@guard.require_permission
def update_model_templates(model_name: str, templates: dict = None, css: str = None) -> str:
    """Update model templates/CSS. Protected."""
    results = {}
    if templates:
        results['templates'] = anki.update_model_templates(model_name, templates)
    if css:
        results['css'] = anki.update_model_styling(model_name, css)
    return str(results)

@mcp.tool()
@guard.require_permission
def add_model_field(model_name: str, field_name: str) -> str:
    """Add field to model. Protected."""
    return str(anki.model_field_add(model_name, field_name))

# --- Admin & CSV Tools ---

@mcp.tool()
@guard.require_permission
def sync_ankiweb() -> str:
    """Synchronize with AnkiWeb (Requires configuration in Anki). Protected."""
    return str(anki.sync())

@mcp.tool()
@guard.require_permission
def export_deck(deck_name: str, output_path: str) -> str:
    """Export a deck to .apkg. Protected."""
    if not guard.validate_path(output_path):
         return "Error: Path not allowed in Sandbox Mode."
    return str(anki.export_package(deck_name, output_path))

@mcp.tool()
@guard.require_permission
def import_deck(package_path: str) -> str:
    """Import an .apkg file. Protected."""
    if not guard.validate_path(package_path):
         return "Error: Path not allowed in Sandbox Mode."
    return str(anki.import_package(package_path))

@mcp.tool()
@guard.require_permission
def import_csv(csv_path: str, deck_name: str, model_name: str = "Basic") -> str:
    """
    Import notes from a CSV file.
    Format: Front,Back (Headerless or ignored for now, naive implementation)
    """
    if not guard.validate_path(csv_path):
         return f"Error: Path {csv_path} not allowed in Sandbox Mode."

    import csv
    results = {"success": 0, "errors": 0}
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            for row in reader:
                if len(row) < 2:
                    continue
                fields = {"Front": row[0], "Back": row[1]}
                # Add extra fields if available and model supports them? 
                # For now simplify to Front/Back
                res = anki.add_note(deck_name, model_name, fields, tags=["csv-import"])
                if isinstance(res, int) or (isinstance(res, dict) and res.get('error') is None):
                    results["success"] += 1
                else:
                    results["errors"] += 1
    except Exception as e:
        return f"CSV Error: {e}"
        
    return str(results)

if __name__ == "__main__":
    mcp.run()
