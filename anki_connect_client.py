import json
import urllib.request
import urllib.error

class AnkiConnectClient:
    def __init__(self, url="http://127.0.0.1:8765"):
        self.url = url

    def invoke(self, action, params=None):
        requestJson = json.dumps({
            "action": action,
            "version": 6,
            "params": params or {}
        }).encode('utf-8')

        try:
            req = urllib.request.Request(self.url, requestJson)
            with urllib.request.urlopen(req) as response:
                result = json.load(response)
        except Exception as e:
            return {"error": str(e)}

        if len(result) != 2:
            return {"error": "response has an unexpected number of fields"}
        if 'error' not in result:
            return {"error": "response is missing required error field"}
        if 'result' not in result:
            return {"error": "response is missing required result field"}
        if result['error'] is not None:
            return {"error": result['error']}
        
        return result['result']

    def find_notes(self, query):
        return self.invoke("findNotes", {"query": query})

    def notes_info(self, note_ids):
        return self.invoke("notesInfo", {"notes": note_ids})

    def add_note(self, deck_name, model_name, fields, tags=None):
        note = {
            "deckName": deck_name,
            "modelName": model_name,
            "fields": fields,
            "options": {
                "allowDuplicate": False,
                "duplicateScope": "deck",
                "duplicateScopeOptions": {
                    "deckName": deck_name,
                    "checkChildren": False,
                    "checkAllModels": False
                }
            },
            "tags": tags or []
        }
        return self.invoke("addNote", {"note": note})
    
    def update_note_fields(self, note_id, fields):
        return self.invoke("updateNoteFields", {"note": {"id": note_id, "fields": fields}})

    def store_media_file(self, filename, data_base64=None, path=None, url=None, delete_existing=False):
        params = {
            "filename": filename,
            "deleteExisting": delete_existing
        }
        if data_base64:
            params["data"] = data_base64
        elif path:
             params["path"] = path
        elif url:
             params["url"] = url
        # If none provided, AnkiConnect might error, let caller handle
        return self.invoke("storeMediaFile", params)

    def get_deck_names(self):
         return self.invoke("deckNames")
    
    def get_deck_names_and_ids(self):
        return self.invoke("deckNamesAndIds")

    def create_deck(self, deck_name):
        return self.invoke("createDeck", {"deck": deck_name})
    
    def get_model_templates(self, model_name):
        return self.invoke("modelTemplates", {"modelName": model_name})
    
    def get_model_styling(self, model_name):
        return self.invoke("modelStyling", {"modelName": model_name})
        
    def update_model_templates(self, model_name, templates):
        # templates is dict { 'Card 1': {'Front': '...', 'Back': '...'} }
        return self.invoke("updateModelTemplates", {"model": {"name": model_name, "templates": templates}})

    def update_model_styling(self, model_name, css):
        return self.invoke("updateModelStyling", {"model": {"name": model_name, "css": css}})
    
    def get_model_field_names(self, model_name):
        return self.invoke("modelFieldNames", {"modelName": model_name})

    def create_model(self, model_name, in_order_fields, css, is_cloze=False, card_templates=None):
       if card_templates is None:
           card_templates = ["Card 1"] # Simple handling for now, AnkiConnect expects names or full dicts?
           # Actually createModel expects particular format.
           # Let's trust usage to standard calls or simple creation.
           pass
       # For now, minimal implementation of what we need
       params = {
           "modelName": model_name,
           "inOrderFields": in_order_fields,
           "css": css,
           "isCloze": is_cloze, 
           "cardTemplates": card_templates
       }
       return self.invoke("createModel", params)

    def sync(self):
        """Synchronize with AnkiWeb."""
        return self.invoke("sync")

    def export_package(self, deck_name, output_path, include_sched=False):
        """Export a deck to an .apkg file."""
        return self.invoke("exportPackage", {
            "deck": deck_name,
            "path": output_path,
            "includeSched": include_sched
        })

    def import_package(self, package_path):
        """Import an .apkg file."""
        return self.invoke("importPackage", {
            "path": package_path
        })

    def model_field_add(self, model_name, field_name):
        # Using modelFieldAdd with flat parameters as discovered by testing
        return self.invoke("modelFieldAdd", {"modelName": model_name, "fieldName": field_name})
