# Docs:
#   List of widgets: https://tkdocs.com/pyref/index.html

from typing import Optional
from tkinter import ttk, filedialog, messagebox
import tkinter as tk

from .chat_gpt import ChatGPT
from .whisperer import Whisperer, WhisperConfig
from .app_exception import AppException
from .sentencizer import Sentencizer

MESSAGE_LENGTH_ENCODING: int = 16
PATH_LENGTH_LIMIT: int = 100
MAX_TEXT_WIDGET_LINES: int = 50

class MainGui:

    # noinspection PyMethodMayBeStatic
    def _on_xscroll(self, scrollbar, first, last):
        scrollbar.set(first, last)
        if float(first) == 0.0 and float(last) == 1.0:
            scrollbar.grid_remove()
        else:
            scrollbar.grid()

    def _on_cover_text_path_xscroll(self, first, last):
        """
        Callback for the horizontal scrollbar that allows to scroll the path the file that contains the cover text
        if it is too long to be displayed in the label.
        """
        self._on_xscroll(self.label_cover_text_path_scrollbar_h, first, last)

    def _on_output_path_xscroll(self, first, last):
        """
        Callback for the horizontal scrollbar that allows to scroll the path the file that contains the path to
        the output file if it is too long to be displayed in the label.
        """
        self._on_xscroll(self.label_output_path_scrollbar_h, first, last)

    def _on_message_path_xscroll(self, first, last):
        """
        Callback for the horizontal scrollbar that allows to scroll the path to the file that contains the message
        to hide, if it is too long to be displayed in the label.
        """
        self._on_xscroll(self.label_message_path_scrollbar_h, first, last)

    def _on_openai_token_path_xscroll(self, first, last):
        """
        Callback for the horizontal scrollbar that allows to scroll the path to the file that contains the OPENAI token
        if it is too long to be displayed in the label.
        """
        self._on_xscroll(self.label_openai_token_scrollbar_h, first, last)

    # noinspection PyMethodMayBeStatic
    def _limit_text_widget_lines(self, text_widget: tk.Text, max_lines: int = MAX_TEXT_WIDGET_LINES) -> None:
        """
        Limits the number of lines in a Text widget to the specified maximum.
        Deletes the oldest lines if the limit is exceeded.
        """
        total_lines = int(text_widget.index('end-1c').split('.')[0])
        if total_lines > max_lines:
            text_widget.delete('1.0', f'{total_lines - max_lines}.0')

    # ----------------------------------------

    def is_message_path_set(self):
        return self.massage_path is not None and len(self.massage_path) > 0

    def is_covertext_path_set(self):
        return self.cover_text_path is not None and len(self.cover_text_path) > 0

    def is_output_path_set(self):
        return self.output_path is not None and len(self.output_path) > 0

    def is_secret_key_set(self):
        return self.secret_key is not None and len(self.secret_key) > 0

    # ----------------------------------------

    def is_covertext_ready(self) -> bool:
        return self.is_message_path_set()

    def is_output_ready(self) -> bool:
        return self.is_covertext_ready() and self.is_covertext_path_set()

    def is_whisper_ready(self) -> bool:
        """
        Returns True if all the required data is available to hide the message.
        """
        return (self.is_secret_key_set()
                and self.is_message_path_set()
                and self.is_covertext_path_set()
                and self.is_output_path_set())

    # noinspection PyMethodMayBeStatic
    def set_text(self, zone: tk.Text, message: str, error=False) -> None:
        zone.config(state="normal")
        zone.delete("1.0", "end")
        if error:
            zone.tag_configure(
                "tag_error",
                foreground="red",
                font=("Segoe UI", 10, "bold"),
            )
            zone.insert("1.0", message, "tag_error")
        else:
            zone.insert("1.0", message)
        zone.config(state="disabled")

    # noinspection PyMethodMayBeStatic
    def sleep(self, nf: tk.Toplevel, seconds: int) -> None:
        if seconds <= 0:
            raise ValueError("seconds must be positive")
        pause_done = tk.BooleanVar(value=False)
        nf.after(ms=seconds, func=lambda: pause_done.set(True))
        nf.wait_variable(pause_done)

    # ----------------------------------------

    def authorized_processing(self) -> None:
        """
        Enables or disables the "whisper" button depending on whether all the required data is available.
        """
        if self.is_whisper_ready():
            self.whisper_button.config(state="normal")
        else:
            self.whisper_button.config(state="disabled")

    def create_window_for_processing_without_openai_token(self) -> tuple[tk.Toplevel, tk.Text, tk.Text, tk.Text, tk.Button, tk.Button, tk.Button, tk.Text]:
        """
        Creates a window for manual reformulation with multiple text areas and buttons.
        """
        nf = tk.Toplevel(self.root)
        nf.title("Manual Reformulation")
        nf.geometry("700x600")

        # Main frame
        frame = ttk.Frame(nf, padding=10)
        frame.grid(column=0, row=0, sticky="nwes")
        nf.columnconfigure(0, weight=1)
        nf.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=0)
        style = ttk.Style(nf)
        bg_color = style.lookup("TFrame", "background")

        # Configure the grid weights for the columns
        frame.rowconfigure(0, weight=0)  # non-editable text zone for displaying the label for the text zone used to display the sentence to reformulate
        frame.rowconfigure(1, weight=1)  # non-editable text zone for displaying the sentence to reformulate
        frame.rowconfigure(2, weight=0)  # non-editable text zone for displaying the label for the text zone used to display the prompt to copy
        frame.rowconfigure(3, weight=1)  # non-editable text zone for displaying the prompt to copy
        frame.rowconfigure(4, weight=0)  # button to copy the prompt to the clipboard
        frame.rowconfigure(5, weight=0)  # non-editable text zone for displaying the label for the text zone used to display enter the reformulation
        frame.rowconfigure(6, weight=1)  # editable text zone used to enter the reformulation
        frame.rowconfigure(7, weight=0)  # bouton "paste the response from the LLM"
        frame.rowconfigure(8, weight=0)  # bouton "test the reformulation"
        frame.rowconfigure(9, weight=1)  # non-editable text zone for the reformulation status

        # Sentence to reformulate
        label_sentence_to_reformulate = ttk.Label(frame, text="Sentence to reformulate (in red):")
        label_sentence_to_reformulate.grid(column=0, row=0, sticky="w", padx=5, pady=(5, 0))

        text_sentence_to_reformulate = tk.Text(frame, wrap="word", height=3, state="disabled")
        text_sentence_to_reformulate.grid(column=0, row=1, sticky="nwes", padx=5, pady=5)

        sentence_scrollbar = ttk.Scrollbar(frame, orient="vertical", command=text_sentence_to_reformulate.yview)
        sentence_scrollbar.grid(column=1, row=1, sticky="ns", padx=(5, 5), pady=5)
        text_sentence_to_reformulate.config(yscrollcommand=sentence_scrollbar.set)

        # Prompt to copy (optional) to the clipboard
        label_prompt_to_copy = ttk.Label(frame, text="You can reformulate the sentence yourself or use this prompt to ask your AI to do it:")
        label_prompt_to_copy.grid(column=0, row=2, sticky="w", padx=5, pady=(5, 0))

        text_prompt_to_copy = tk.Text(frame, wrap="word", height=4, state="disabled")
        text_prompt_to_copy.grid(column=0, row=3, sticky="nwes", padx=5, pady=5)

        prompt_scrollbar = ttk.Scrollbar(frame, orient="vertical", command=text_prompt_to_copy.yview)
        prompt_scrollbar.grid(column=1, row=3, sticky="ns", padx=(5, 5), pady=5)
        text_prompt_to_copy.config(yscrollcommand=prompt_scrollbar.set)

        # Button for copying the prompt to the clipboard
        def copy_prompt():
            content = text_prompt_to_copy.get("1.0", "end-1c")
            nf.clipboard_clear()
            nf.clipboard_append(content)

        button_copy_prompt = tk.Button(frame, text="Copy the prompt", command=copy_prompt)
        button_copy_prompt.grid(column=0, row=4, sticky="ew", padx=5, pady=5)

        # Zone for the reformulation
        label_reformulation = ttk.Label(frame, text="Reformulation:")
        label_reformulation.grid(column=0, row=5, sticky="w", padx=5, pady=(5, 0))

        text_reformulation = tk.Text(frame, wrap="word", height=4)
        text_reformulation.grid(column=0, row=6, sticky="nwes", padx=5, pady=5)

        reformulation_scrollbar = ttk.Scrollbar(frame, orient="vertical", command=text_reformulation.yview)
        reformulation_scrollbar.grid(column=1, row=6, sticky="ns", padx=(5, 5), pady=5)
        text_reformulation.config(yscrollcommand=reformulation_scrollbar.set)

        # Tag used to highlight the sentence.original_text in red + bold
        text_sentence_to_reformulate.tag_configure(
            "to_reformulate",
            foreground="red",
            font=("Segoe UI", 10, "bold"),
        )

        text_sentence_to_reformulate.tag_configure(
            "to_context",
            foreground="grey",
            font=("Segoe UI", 10, "italic"),
        )

        # Button to paste the reformulation from the clipboard
        def paste_from_clipboard():
            try:
                clipboard_content = nf.clipboard_get()
                text_reformulation.delete("1.0", "end")
                text_reformulation.insert("1.0", clipboard_content)
            except tk.TclError:
                pass  # Clipboard is empty or inaccessible

        paste_button = tk.Button(frame, text="Paste", command=paste_from_clipboard)
        paste_button.grid(column=0, row=7, sticky="ew", padx=5, pady=5)

        # Button to test the reformulation
        test_button = tk.Button(frame, text="Test the reformulation", state="disabled")
        test_button.grid(column=0, row=8, sticky="ew", padx=5, pady=5)

        def update_test_button_state(_event=None) -> None:
            # Reset modified flag so <<Modified>> keeps firing
            if text_reformulation.edit_modified():
                text_reformulation.edit_modified(False)
            has_text = bool(text_reformulation.get("1.0", "end-1c").strip())
            test_button.config(state=("normal" if has_text else "disabled"))

        text_reformulation.bind("<<Modified>>", update_test_button_state)
        text_reformulation.edit_modified(False)
        update_test_button_state()

        text_status = tk.Text(frame, wrap="word", height=2, state="disabled", bg=bg_color, relief="flat", borderwidth=0, highlightthickness=0)
        text_status.grid(column=0, row=9, sticky="ew", padx=5, pady=(0, 5))

        return nf, text_sentence_to_reformulate, text_prompt_to_copy, text_reformulation, button_copy_prompt, paste_button, test_button, text_status

    def create_window_for_processing_with_openai_token(self) -> tuple[tk.Toplevel, tk.Text, tk.Button]:
        nf = tk.Toplevel(self.root)
        nf.title("Whispering...")
        nf.geometry("600x400")

        # Frame principal
        frame = ttk.Frame(nf, padding=10)
        frame.grid(column=0, row=0, sticky="nwes")
        nf.columnconfigure(0, weight=1)
        nf.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        # Zone de texte T
        text_widget = tk.Text(frame, wrap="word")
        text_widget.grid(column=0, row=0, sticky="nwes", padx=5, pady=5)

        # Scrollbar pour la zone de texte
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=text_widget.yview)
        scrollbar.grid(column=1, row=0, sticky="ns", pady=5)
        text_widget.config(yscrollcommand=scrollbar.set)

        # Bouton OK (initialement désactivé)
        ok_button = tk.Button(frame, text="OK", state=tk.DISABLED, command=nf.destroy) # type: ignore
        ok_button.grid(column=0, row=1, sticky="ew", padx=5, pady=5)

        return nf, text_widget, ok_button

    def whisper_with_openai_api_token(self,
                                      language: str,
                                      covert_text_path: str,
                                      needle_path: str,
                                      secret_key: str,
                                      output_path: str,
                                      openai_token: str) -> None:
        """
        Perform whispering with an OpenAI token for the given language.
        """
        config = WhisperConfig(language_code=language,
                               length_encoding=MESSAGE_LENGTH_ENCODING,
                               covertext_path=covert_text_path,
                               needle_path=needle_path,
                               output_path=output_path,
                               secret_key=secret_key,
                               context_length=3,
                               chat_gpt_api_key=openai_token,
                               debug_dir=None,
                               overwrite=True)

        whisperer = Whisperer(config=config)
        # whisperer.set_test_mode() # Debug - to be removed

        # Create the window for displaying the processing results.
        nf, text_widget, ok_button = self.create_window_for_processing_with_openai_token()
        text_widget.see(tk.END)
        nf.update()

        # Load the cover text.
        text_widget.insert(tk.END, f"Loading:\n\n")
        nf.update()
        for sentence, _ in whisperer.init():
            text_widget.insert(tk.END, f"{sentence}\n\n")
            self._limit_text_widget_lines(text_widget)
            text_widget.see(tk.END)
            nf.update()

        # Hide the message.
        text_widget.insert(tk.END, f"\nHiding:\n\n")
        nf.update()
        for reformulation in whisperer.whisper_with_openai_api_token():
            text_widget.insert(tk.END, f"{reformulation.original_text} -> {reformulation.reformulation}\n\n")
            text_widget.see(tk.END)
            self._limit_text_widget_lines(text_widget)
            nf.update()
        whisperer.destroy()

        text_widget.insert(tk.END, "DONE\n\n")
        text_widget.see(tk.END)
        nf.update()
        ok_button.config(state=tk.NORMAL)  # type: ignore

    def create_progress_box(self, title: str) -> tuple[tk.Toplevel, ttk.Progressbar]:
        fm = tk.Toplevel(self.root)
        fm.title("Loading...")
        fm.geometry("400x100")
        fm.transient(self.root)
        fm.grab_set()

        frame = ttk.Frame(fm, padding=20)
        frame.grid(column=0, row=0, sticky="nwes")
        fm.columnconfigure(0, weight=1)
        fm.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

        label = ttk.Label(frame, text=title)
        label.grid(column=0, row=0, pady=(0, 10), sticky="ew")

        progressbar = ttk.Progressbar(frame, mode='indeterminate')
        progressbar.grid(column=0, row=1, sticky="ew")
        progressbar.start(10)
        fm.update()

        return fm, progressbar

    def whisper_without_openai_api_token(self,
                                         language: str,
                                         covert_text_path: str,
                                         needle_path: str,
                                         secret_key: str,
                                         output_path: str, ):
        config = WhisperConfig(language_code=language,
                               length_encoding=MESSAGE_LENGTH_ENCODING,
                               covertext_path=covert_text_path,
                               needle_path=needle_path,
                               output_path=output_path,
                               secret_key=secret_key,
                               context_length=3,
                               chat_gpt_api_key=None,
                               debug_dir=None,
                               overwrite=True)
        whisperer = Whisperer(config=config)

        # Load the cover text. Display a modal window containing a progress bar.
        fm, progressbar = self.create_progress_box("Loading the cover text...")
        for _, _ in whisperer.init():
            fm.update()
        progressbar.stop()
        fm.destroy()

        # Create the window that provides instructions for the user.
        (nf,
         text_sentence_to_reformulate,
         text_prompt_to_copy,
         text_reformulation,
         button_copy_prompt,
         paste_button,
         test_button,
         text_status) = self.create_window_for_processing_without_openai_token()

        try:
            # Set handlers for the "test" button. This handler will be called when the user clicks the button.
            # The variable "test_pressed" will be set to True when the user clicks the button.
            test_pressed = tk.BooleanVar(value=False)

            def on_test_clicked() -> None:
                test_pressed.set(True)

            test_button.config(command=on_test_clicked)

            for (sentence, previous_sentences, next_sentences, prompt) in whisperer.whisper_without_openai_api_token():
                # print(f"Reformulating sentence: {sentence.original_text}")
                # print(f"Prompt: {prompt}")

                # Print the sentence to reformulate.
                previous = ' '.join(s.original_text for s in previous_sentences)
                following = ' '.join(s.original_text for s in next_sentences)
                text_sentence_to_reformulate.config(state="normal")
                text_sentence_to_reformulate.delete("1.0", "end")
                text_sentence_to_reformulate.insert(tk.END, f"...{previous}\n\n", ("to_context",))
                text_sentence_to_reformulate.insert(tk.END, sentence.original_text, ("to_reformulate",))
                text_sentence_to_reformulate.insert(tk.END, f"\n\n{following}...", ("to_context",))
                text_sentence_to_reformulate.config(state="disabled")
                nf.update()

                # Print the prompt to copy.
                text_prompt_to_copy.config(state="normal")
                text_prompt_to_copy.delete("1.0", "end")
                text_prompt_to_copy.insert(tk.END, prompt)
                text_prompt_to_copy.config(state="disabled")

                while True:
                    # Clear the reformulation text box.
                    text_reformulation.delete("1.0", "end")
                    test_pressed.set(False)

                    # Wait for the user to submit a reformulation.
                    self.set_text(text_status, "Waiting for the user to submit a reformulation...")
                    nf.wait_variable(test_pressed)
                    reformulation_text = text_reformulation.get("1.0", "end-1c").strip()

                    # Test the reformulation.
                    print(f"Reformulation: {reformulation_text}", flush=True)
                    if Whisperer.check_reformulation(reformulation_text, sentence.hash, sentence.expected_bit):
                        # The reformulation is valid.
                        print(f"Reformulation is *VALID*", flush=True)
                        self.set_text(text_status, "Reformulation is valid!")
                        self.sleep(nf, 1500)
                        break

                    print(f"Reformulation is *NOT* valid", flush=True)
                    self.set_text(text_status, "Reformulation is not valid! Please try again.", error=True)
                    self.sleep(nf, 1500)

                # Save the reformulation.
                whisperer.save_reformulation(sentence.id, reformulation_text)

                # Delete the reformulation text (this will deactivate the test button).
                text_reformulation.delete("1.0", "end")
                nf.update()

        except AppException as e:
            print(f"An error occurred: {e}")
            messagebox.showerror("Error", f"{e}")
            if e.fatal:
                self.root.destroy()
            return


        print("Done!")



    def on_whisper_button_click(self) -> None:
        """
        Callback function executed when the "whisper" button is clicked.
        """
        language = Sentencizer.get_language_code(self.language_combobox.get())
        covert_text_path: str = self.label_cover_text_path.get( "1.0", "end-1c").strip()
        needle_path: str = self.label_message_path.get( "1.0", "end-1c").strip()
        output_path: str = self.label_output_path.get( "1.0", "end-1c").strip()
        secret_key: str = self.secret_key_var.get()

        try:
            if self.has_openai_token_var.get():
                openai_token_path: str = self.label_openai_token_path.get( "1.0", "end-1c").strip()
                openai_token = ChatGPT.load_token(openai_token_path)
                self.whisper_with_openai_api_token(language,
                                                   covert_text_path,
                                                   needle_path,
                                                   secret_key,
                                                   output_path,
                                                   openai_token)
            else:
                self.whisper_without_openai_api_token(language, covert_text_path, needle_path, secret_key, output_path)

        except AppException as e:
            messagebox.showerror("Error", f"{e}")
            if e.fatal:
                self.root.destroy()
            return
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred: {e}")
            return

    def on_openai_token_checkbox_changed(self) -> None:
        """
        Callback function executed when the OpenAI token checkbox state changes.
        """
        if self.has_openai_token_var.get():
            # Print the button and the label
            self.select_openai_token_path_button.grid()
            self.label_openai_token_path.grid()
        else:
            self.select_openai_token_path_button.grid_remove()
            self.label_openai_token_path.grid_remove()
            self.clear_openai_token_path()

    def on_secret_key_changed(self, *args) -> None:
        """
        Callback function executed when the secret key entry content changes.
        """
        self.secret_key = self.secret_key_var.get()
        self.authorized_processing()

    def clear_massage_path(self) -> None:
        """
        Clears the text in the label widget used to display the path to the file that contains the message to hide.
        """
        self.label_message_path.config(state="normal")
        self.label_message_path.delete("1.0", "end")
        self.label_message_path.config(state="disabled")

    def set_massage_path(self, text: str) -> None:
        """
        Sets the text in the label widget used to display the path to the file that contains the message to hide.
        """
        self.clear_massage_path()
        self.label_message_path.config(state="normal")
        self.label_message_path.insert("1.0", text)
        self.label_message_path.config(state="disabled")

    def clear_cover_text_path(self) -> None:
        """
        Clears the text in the label widget used to display the path to the file that contains the cover text.
        """
        self.label_cover_text_path.config(state="normal")
        self.label_cover_text_path.delete("1.0", "end")
        self.label_cover_text_path.config(state="disabled")

    def clear_output_path(self) -> None:
        """
        Clears the text in the label widget used to display the path to the output file.
        """
        self.label_output_path.config(state="normal")
        self.label_output_path.delete("1.0", "end")
        self.label_output_path.config(state="disabled")

    def set_cover_text_path(self, text: str) -> None:
        """
        Sets the text in the label widget used to display the path to the file that contains the cover text.
        """
        self.clear_cover_text_path()
        self.label_cover_text_path.config(state="normal")
        self.label_cover_text_path.insert("1.0", text)
        self.label_cover_text_path.config(state="disabled")

    def set_output_path(self, text: str) -> None:
        """
        Sets the text in the label widget used to display the path to the output file.
        """
        self.clear_output_path()
        self.label_output_path.config(state="normal")
        self.label_output_path.insert("1.0", text)
        self.label_output_path.config(state="disabled")

    def select_message_path(self) -> None:
        """
        Opens a file dialog widget used to select the message to hide.
        """
        self.massage_path = filedialog.Open(self.root).show()
        self.authorized_processing()
        if not self.is_message_path_set():
            return
        self.set_massage_path(self.massage_path)
        if self.is_covertext_ready():
            self.select_cover_text.config(state="normal")
            self.clear_cover_text_path()

    def select_cover_text_path(self) -> None:
        """
        Opens a file dialog widget to select the cover text to use.
        """
        self.cover_text_path = filedialog.Open(self.root).show()
        self.authorized_processing()
        if not self.is_covertext_path_set():
            return
        self.set_cover_text_path(self.cover_text_path)
        if self.is_output_ready():
            self.select_output_path.config(state="normal")
            self.clear_output_path()

    def select_output_path(self) -> None:
        """
        Opens a file dialog widget to select the path to the output file.
        """
        self.output_path = filedialog.asksaveasfilename(parent=self.root)
        self.authorized_processing()
        if not self.is_output_path_set():
            return
        self.set_output_path(self.output_path)

    def select_openai_token(self) -> None:
        """
        Opens a file dialog widget to select the OpenAI token file.
        """
        self.openai_token_path = filedialog.Open(self.root).show()
        if self.openai_token_path is None:
            return
        self.set_openai_token_path(self.openai_token_path)

    def clear_openai_token_path(self) -> None:
        """
        Clears the text in the label widget used to display the path to the OpenAI token file.
        """
        self.label_openai_token_path.config(state="normal")
        self.label_openai_token_path.delete("1.0", "end")
        self.label_openai_token_path.config(state="disabled")

    def set_openai_token_path(self, text: str) -> None:
        """
        Sets the text in the label widget used to display the path to the OpenAI token file.
        """
        self.clear_openai_token_path()
        self.label_openai_token_path.config(state="normal")
        self.label_openai_token_path.insert("1.0", text)
        self.label_openai_token_path.config(state="disabled")

    def __init__(self):
        self.massage_path: Optional[str] = None
        self.cover_text_path: Optional[str] = None
        self.output_path: Optional[str] = None
        self.openai_token_path: Optional[str] = None
        self.secret_key: Optional[str] = None

        self.root = tk.Tk()
        self.root.title("Whisper")

        # Note that certain variables need to be created after the root Tk object is created.
        self.has_openai_token_var = tk.BooleanVar()
        self.secret_key_var = tk.StringVar()

        style = ttk.Style()

        mainframe = ttk.Frame(self.root, padding=(3, 3, 12, 12))
        mainframe.grid(column=0, row=0, sticky="nwes")
        bg_color = style.lookup("TFrame", "background")

        mainframe.columnconfigure(0, weight=0)
        mainframe.columnconfigure(1, weight=1)

        # Create the form used to select the message to hide
        # Lines: 0, 1
        select_message = tk.Button(mainframe, text="Select the message to hide", command=self.select_message_path)
        select_message.grid(column=0, row=0, sticky="ew")

        self.label_message_path = tk.Text(mainframe, width=PATH_LENGTH_LIMIT, height=1, state="disabled", bg=bg_color, relief="flat", borderwidth=0, padx=10, wrap="none")
        self.label_message_path.grid(column=1, row=0, sticky="ew")

        self.label_message_path_scrollbar_h = ttk.Scrollbar(mainframe, orient="horizontal", command=self.label_message_path.xview)
        self.label_message_path_scrollbar_h.grid(column=1, row=1, sticky="ew", padx=10)
        self.label_message_path.config(xscrollcommand=self.label_message_path_scrollbar_h.set)
        self.label_message_path_scrollbar_h.grid_remove()
        self.label_message_path.config(xscrollcommand=self._on_message_path_xscroll)

        # Create the form used to select the cover text
        # Lines: 2, 3
        self.select_cover_text = tk.Button(mainframe, text="Select the cover text", command=self.select_cover_text_path, state="disabled")
        self.select_cover_text.grid(column=0, row=2, sticky="ew")

        self.label_cover_text_path = tk.Text(mainframe, width=PATH_LENGTH_LIMIT, height=1, state="disabled", bg=bg_color, relief="flat", borderwidth=0, padx=10, wrap="none")
        self.label_cover_text_path.grid(column=1, row=2, sticky="ew")

        self.label_cover_text_path_scrollbar_h = ttk.Scrollbar(mainframe, orient="horizontal", command=self.label_cover_text_path.xview)
        self.label_cover_text_path_scrollbar_h.grid(column=1, row=3, sticky="ew", padx=10)
        self.label_cover_text_path.config(xscrollcommand=self.label_cover_text_path_scrollbar_h.set)
        self.label_cover_text_path_scrollbar_h.grid_remove()
        self.label_cover_text_path.config(xscrollcommand=self._on_cover_text_path_xscroll)

        # Create the form used to select the output file path.
        # Lines: 4, 5
        self.select_output_path = tk.Button(mainframe, text="Select the output path", command=self.select_output_path, state="disabled")
        self.select_output_path.grid(column=0, row=4, sticky="ew")

        self.label_output_path = tk.Text(mainframe, width=PATH_LENGTH_LIMIT, height=1, state="disabled", bg=bg_color, relief="flat", borderwidth=0, padx=10, wrap="none")
        self.label_output_path.grid(column=1, row=4, sticky="ew")

        self.label_output_path_scrollbar_h = ttk.Scrollbar(mainframe, orient="horizontal", command=self.label_output_path.xview)
        self.label_output_path_scrollbar_h.grid(column=1, row=5, sticky="ew", padx=10)
        self.label_output_path.config(xscrollcommand=self.label_output_path_scrollbar_h.set)
        self.label_output_path_scrollbar_h.grid_remove()
        self.label_output_path.config(xscrollcommand=self._on_output_path_xscroll)

        # Select the language of the cover text
        # Lines: 6
        label_language = tk.Label(mainframe, text="Language:", bg=bg_color)
        label_language.grid(column=0, row=6, sticky="w", padx=(0, 10))

        self.language_combobox = ttk.Combobox(mainframe, state="readonly", values=Sentencizer.get_languages_names())
        self.language_combobox.grid(column=1, row=6, sticky="ew", padx=10)
        self.language_combobox.current(0)

        # Create the form used to enter the secret key
        # Lines: 7
        label_secret_key = tk.Label(mainframe, text="Secret key:", bg=bg_color)
        label_secret_key.grid(column=0, row=7, sticky="w", padx=(0, 10))
        self.secret_key_var.trace("w", self.on_secret_key_changed)

        self.secret_key_entry = tk.Entry(mainframe, show="*", textvariable=self.secret_key_var)
        self.secret_key_entry.grid(column=1, row=7, sticky="ew", padx=10)

        # OpenAI token checkbox
        # Lines: 8

        self.has_openai_token_checkbox = tk.Checkbutton(
            mainframe,
            text="I have an OpenAI token",
            variable=self.has_openai_token_var,
            command=self.on_openai_token_checkbox_changed
        )
        self.has_openai_token_checkbox.grid(column=1, row=8, sticky="w", padx=10, pady=(10, 0))

        # OpenAI token file selection (hidden by default)
        # Lines: 9, 10
        self.select_openai_token_path_button = tk.Button(mainframe, text="Select OpenAI token file",
                                                         command=self.select_openai_token)
        self.select_openai_token_path_button.grid(column=0, row=9, sticky="ew")
        self.select_openai_token_path_button.grid_remove()

        self.label_openai_token_path = tk.Text(mainframe, width=PATH_LENGTH_LIMIT, height=1, state="disabled", bg=bg_color,
                                               relief="flat",
                                               borderwidth=0, padx=10, wrap="none")
        self.label_openai_token_path.grid(column=1, row=9, sticky="ew")
        self.label_openai_token_path.grid_remove()

        self.label_openai_token_scrollbar_h = ttk.Scrollbar(mainframe, orient="horizontal", command=self.label_openai_token_path.xview)
        self.label_openai_token_scrollbar_h.grid(column=1, row=10, sticky="ew", padx=10)
        self.label_openai_token_path.config(xscrollcommand=self.label_openai_token_scrollbar_h.set)
        self.label_openai_token_scrollbar_h.grid_remove()
        self.label_openai_token_path.config(xscrollcommand=self._on_openai_token_path_xscroll)

        # Create the button used to hide the message
        # Lines: 11
        self.whisper_button = tk.Button(mainframe, text="whisper", command=self.on_whisper_button_click, state="disabled")
        self.whisper_button.grid(column=1, row=11, sticky="e", padx=10, pady=(10, 0))




