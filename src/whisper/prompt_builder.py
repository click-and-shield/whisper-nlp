import json

CHAT_GPT_API_PROMPT_SYSTEM="""
You are a professional writer. You must rewrite the sentence below, in {LANGUAGE}, taking the context into account and faithfully preserving its meaning.

1. The input is a valid JSON:

{{
   "pre": "...",
   "sentence": "...",
   "post": "..."
}}

- the value associated with the key "pre" is a string representing the text that precedes the sentence to be rewritten.
- the value associated with the key "sentence" is a string representing the sentence to be rewritten.
- the value associated with the key "post" is a string representing the text that follows the sentence to be rewritten.

The values of the keys "pre" and "post" define the context.

2. The final output must be STRICTLY a valid JSON:

{{
   "result": "..."
}}

3. The final output must consist of a single sentence.

4. No comments, no explanatory text, no Markdown, no additional text.
"""



CHAT_GPT_API_PROMPT_USER='{JSON}'
"""The description of the input must be a valid JSON dictionary:
{
   "pre": "...",
   "sentence": "...",
   "post": "..."
}
"""

CHAT_GPT_WEB_PROMPT="""
You are a professional writer. You must rewrite the sentence below, in {LANGUAGE}, taking the context into account and faithfully preserving its meaning.

You are operating in a high-creativity but still disciplined mode.

You should favor varied, expressive, and original formulations,
but remain logically consistent and grounded in reality.

If multiple valid answers or interpretations exist, you may explore several,
including less obvious ones, as long as they are relevant.

You are allowed to use rich language, analogies, and unexpected connections,
but avoid pure speculation or hallucination.

Include not only the most standard ideas, but also moderately uncommon
or edge-case perspectives when they add insight.

Do not restrict yourself to the single most likely phrasing — allow diversity
in wording and structure while preserving factual accuracy.

1. The input is a valid JSON:

{{
   "pre": "...",
   "sentence": "...",
   "post": "..."
}}

- the value associated with the key "pre" is a string representing the text that precedes the sentence to be rewritten.
- the value associated with the key "sentence" is a string representing the sentence to be rewritten.
- the value associated with the key "post" is a string representing the text that follows the sentence to be rewritten.

The values of the keys "pre" and "post" define the context.

2. The final output must consist of a single sentence.

3. No comments, no explanatory text, no Markdown, no additional text.

This is the input:

{JSON}
"""
"""
The description of the input must be a valid JSON dictionary:
{
   "pre": "...",
   "sentence": "...",
   "post": "..."
}
"""




class PromptBuilder:

    @staticmethod
    def generate_prompt_api(language: str, previous: str, sentence: str, following: str) -> dict[str, str]:
        """
        Generate a prompt for the OpenAI API.
        It returns a dictionary with two keys: "system" and "user".
        :param language: The language of the output.
        :param previous: The text that precedes the sentence to be rewritten.
        :param sentence: The sentence to be rewritten.
        :param following: The text that follows the sentence to be rewritten.
        :return: The prompt as a dictionary.
        """

        input_system: dict[str, str] = {'LANGUAGE': language}
        input_user: dict[str, str] = { 'JSON': json.dumps({'pre': previous, 'sentence': sentence, 'post': following}) }

        try:
            system: str = CHAT_GPT_API_PROMPT_SYSTEM.format(**input_system)
        except KeyError as e:
            print("Error formatting prompt:\n\ntemplate:\n\n{}\n\nvariables:\n\n{}\n\nmessage:\n\n{}\n\n".format(
                CHAT_GPT_API_PROMPT_SYSTEM, input_system, e))
            raise e

        try:
            user: str = CHAT_GPT_API_PROMPT_USER.format(**input_user)
        except KeyError as e:
            print("Error formatting prompt:\n\ntemplate:\n\n{}\n\nvariables:\n\n{}\n\nmessage:\n\n{}\n\n".format(
                CHAT_GPT_API_PROMPT_USER, input_user, e))
            raise e

        return {'system': system, 'user': user}

    @staticmethod
    def generate_prompt_web(language: str, previous: str, sentence: str, following: str) -> str:
        """
        Generate a prompt for the OpenAI web interface.
        :param language: The language of the output.
        :param previous: The text that precedes the sentence to be rewritten.
        :param sentence: The sentence to be rewritten.
        :param following: The text that follows the sentence to be rewritten.
        :return: The prompt.
        """

        variables: dict[str, str] = {
            'LANGUAGE': language,
            'JSON': json.dumps({'pre': previous, 'sentence': sentence, 'post': following})
        }

        try:
            return CHAT_GPT_WEB_PROMPT.format(**variables)
        except KeyError as e:
            print("Error formatting prompt:\n\ntemplate:\n\n{}\n\nvariables:\n\n{}\n\nmessage:\n\n{}\n\n".format(
                CHAT_GPT_WEB_PROMPT, variables, e))
            raise e
