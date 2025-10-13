import os
import configparser
import find_pattern
import write
import spacy
import process_text
import pandas as pd
import analyze_freq
import numpy as np

nlp = spacy.load("en_core_web_sm")
def load_config(config_path):
    config = configparser.ConfigParser()
    config.read(config_path)
    regex_file = config["Paths"]["regex_file"]
    tree_tagger_cmd = config["Paths"]["tree_tagger_cmd"]
    return regex_file, tree_tagger_cmd

def get_verb_count(text):
    # 2. Process the text
    doc = nlp(text)
    
    root_verb_count = 0
    root_verbs = []
    
    # 3. Iterate over the sentences in the Doc
    for sent in doc.sents:
        # Get the root token of the current sentence
        root_token = sent.root

        # Check if the root token's part-of-speech (POS) tag is a verb ('VERB')
        # OR an auxiliary verb ('AUX'). Forms of 'be' are often tagged as AUX.
        if root_token.pos_ == "VERB" or root_token.pos_ == "AUX":
            root_verbs.append(root_token.text)
        
    return root_verbs

def run_one(config, sentence):
    regex_file, tree_tagger_cmd = load_config(config_path)
    regexes = find_pattern.load_regex_patterns(regex_file)
    processed_sentence = process_text.get_token_from_text(sentence, nlp)
    tagged_sentence = process_text.run_text_procesesor(processed_sentence, tree_tagger_cmd)
    annotated_data = find_pattern.get_pattern_and_span(processed_sentence, tagged_sentence, regexes)
    df = write.convert_data_to_dataframe(processed_sentence, annotated_data)
    return df

def run_multiple(config_path, input_text):
    regex_file, tree_tagger_cmd = load_config(config_path)
    regexes = find_pattern.load_regex_patterns(regex_file)
    sentences = [str(s) for s in nlp(input_text).sents]
    num_sentences = len(sentences)
    all_sentences = {}

    # instead of providing the pattern frequency analysis, we will display color-coded sentence analysis.
    summaryList = []
    sentenceList = []
    for sent_id, sentence in enumerate(sentences):
        processed_sentence = process_text.get_token_from_text(sentence, nlp)
        tagged_sentence = process_text.run_text_procesesor(processed_sentence, tree_tagger_cmd)
        annotated_data = find_pattern.get_pattern_and_span(processed_sentence, tagged_sentence, regexes)
        df = write.convert_data_to_dataframe(processed_sentence, annotated_data)
        sentenceList.append(df)
        root_verbs = get_verb_count(sentence)
        df_summary = write.get_colorcoded_sentence(sent_id, df, root_verbs)
        summaryList.append(df_summary)

    # instead of providing the pattern frequency analysis, we will display color-coded analysis by s.
    df_sent_summary = pd.concat(summaryList, axis=0)
    df_sent_all = pd.concat(sentenceList, axis=0)
    return df_sent_summary 

if __name__ == '__main__':
    import sys
   
    config_path = sys.argv[1]
    input_text = sys.argv[2]
    config = configparser.ConfigParser()
    config.read(config_path)
    mode = config["Analysis"]["unit"]

    if 'sentence' in mode: 
        df = run_one(config_path, input_text)
        output = df.to_json()
    else:
        all_df = run_multiple(config_path, input_text)
        all_df = all_df.set_index('Sentence_id')
        output = all_df.to_json()
    print(output)
