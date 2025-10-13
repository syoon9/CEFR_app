import json
import pandas as pd
import numpy as np

def write_json(output, output_json_path):
    # Write data to JSON file
    with open(out_json_path, "w", encoding="utf-8") as out_file:
        output = json.dumps(data,  ensure_ascii=False, indent=2)
        out_file.write(output)

def highlight_na(val):
    return '' if pd.isna(val) else val

def create_annotated_dataframe(original_sentence: str, cefrj_annotation: dict) -> pd.DataFrame:
    """
    Creates a Pandas DataFrame where each row corresponds to a word in the
    original sentence, and includes associated CEFRJ annotation details.

    The annotation details (pattern_id, expression, actual_phrase) are mapped
    to the words based on their start and end word indices.

    Args:
        original_sentence (str): The student's original sentence.
        cefrj_annotation (dict): A Python dictionary containing CEFRJ annotation details
                                 with the following nested structure:
                                 {
                                     pattern_id (int): [
                                             {
                                                 "CEFR": str,
                                                 "eng_grammatical_pattern": str,
                                                 "explanation": str,
                                                 "start_word_index": int,
                                                 "end_word_index": int,
                                                 "actual_string": str, 
                                                 
                                             },
                                             ...
                                         ]
                                     },
                                     ...
                                 }

    Returns:
        pd.DataFrame: A Pandas DataFrame with columns:
                      'word_id', 'word', 'pattern_id', 'explanation', 'actual_phrase'.
    """
    # 1. Tokenize the original sentence into words
    # A simple split() is used here. For more robust tokenization (handling punctuation,
    # contractions, etc.), consider using libraries like NLTK or spaCy.
    words = original_sentence.split()
    j = len(words)
    
    # 2. Create the initial DataFrame with word_id and word
    # Initialize pattern_id, expression, and actual_phrase columns with None
    # These will be filled in based on the CEFRJ_annotation.
    df = pd.DataFrame({
        'word_id': pd.Series(range(len(words)), dtype='Int64'),
        'word': words,
        'CEFRLevel': None,
        'CEFRRange': None,
        'CEFRJ_id': None,
        'grammatical_item': None,
        #'grammatical_item_JP': None,
        #'sentence_type': None,
        'actual_phrase': None
    })
    
    # 3. Process the CEFRJ_annotation and map details to the DataFrame
    pattern_assignment_status = {i: True for i in range(j)}
    for pattern_id, pattern_list in cefrj_annotation.items():
        # pattern_data_by_explanation is a list of dictionary
        for pattern_info in pattern_list:
            start_index = pattern_info['start_word_index']

            # NOTE: one word may be aligned to multiple patterns 
            # (if yes, we will add a new row with the same word-id)
            assignment_status = pattern_assignment_status[start_index]
            if assignment_status: 
                current_index = start_index
                pattern_assignment_status[start_index] = False
            else:
                current_index = j
                j += 1
            df.loc[current_index, 'word_id'] = int(start_index)
            df.loc[current_index, 'CEFRLevel'] = pattern_info['CEFR']
            df.loc[current_index, 'CEFRRange'] = pattern_info['CEFR_Range']
            #df.loc[current_index, 'sentence_type'] = pattern_info['sentence_type_JP']
            df.loc[current_index, 'CEFRJ_id'] = pattern_id
            df.loc[current_index, 'grammatical_item'] = pattern_info['explanation']
            #df.loc[current_index, 'grammatical_item_JP'] = pattern_info['explanation_JP']
            df.loc[current_index, 'actual_phrase'] = pattern_info['actual_string']

    return df

def convert_data_to_dataframe(sentence, cefr_annotation):
    df_cefr = create_annotated_dataframe(sentence, cefr_annotation)
    df_cefr = df_cefr.sort_values(by='word_id')
    df_cefr = df_cefr.map(highlight_na)
    return df_cefr


# Define the color map with new keys and light shades
COLOR_MAP = {
    'A1': 'background-color: #FFFF99;',  # Yellow
    'A2': 'background-color: #90EE90;',  # Light Green
    'B1': 'background-color: #FFB6C1;',  # Light Pink
    'B2': 'background-color: #F08080;',  # Light Red (or Coral/Light Salmon for a "lighter red")
    'C1': 'background-color: #ADD8E6;',  # Light Blue
    'C2': 'background-color: #D3D3D3;',  # Grey (Light Grey)
}
DEFAULT_STYLE = 'background-color: transparent;'

def apply_color_to_word(word, color_key):
    """Wraps a word in a <span> with the corresponding background color style."""
    style = COLOR_MAP.get(color_key, DEFAULT_STYLE)
    # Note: Added margin/padding for better visibility if needed
    return f'<span style="{style} padding: 2px 4px; border-radius: 3px;">{word}</span>'

def get_colorcoded_sentence(sentence_id, input_df, root_verbs):
    """
    Processes the word-level analysis DataFrame, generates a colored sentence,
    creates a summary DataFrame, and converts it to HTML for display.
    """
    
    # 1. Generate the HTML-colored sentence
    colored_sentence_parts = []
    
    # Iterate through each row of the input_df to get the word and its level
    word_ids = input_df['word_id'].unique() 
    grouped = input_df.groupby('word_id')
    for word_id in word_ids:
        df_word = grouped.get_group(word_id)
        
        words = df_word['word'].tolist()
        word = words[0]
        # Ensure CEFRLevel is treated as a string key (e.g., 'A1', 'B2')
        cefr_levels = df_word['CEFRLevel'].tolist()
        cefr_levels_reverse = sorted(cefr_levels, reverse=True)
        cefr_level = cefr_levels[0]
 
        colored_word = apply_color_to_word(word, cefr_level)
        colored_sentence_parts.append(colored_word)

    # Reconstruct the full sentence string with colored spans
    colored_sentence_html = " ".join(colored_sentence_parts)
    
    # Extract the original input sentence (for the uncolored display part)
    input_sentence = " ".join(input_df['word'].tolist())

    # 2. Create the OUTPUT Summary DataFrame
    
    # Calculate summary metrics
    total_words = len(input_df)
    
    output_df = pd.DataFrame({
        'Sentence_id' : [sentence_id],
        'Sentence': [colored_sentence_html],
        'Words': [total_words],
        'Verbs': [','.join(root_verbs)]}
    )
    return output_df
