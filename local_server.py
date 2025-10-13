import cgi
import subprocess
import os
import traceback
import pandas as pd
from http.server import HTTPServer, BaseHTTPRequestHandler
import json

# Your existing analysis functions would go here, for example:
def process_sentence(submitted_text):
    # Return the HTML string for the result.
    # --- Add the print statement here ---
    print(f"Received one sentencee and run single_sentence analyzer: {submitted_text}")

    # Define the shell command to run your rater script
    command = [
        "python3",
        "/app/CEFRJ_annotator/main.py",
        "/app/CEFRJ_annotator/config_sentence.ini",
        submitted_text
    ]
    return command

def process_text(submitted_text):
    # This is where your text analysis logic resides.
    # Return the HTML string for the result.
    # Return the HTML string for the result.
    # --- Add the print statement here ---
    print(f"Received one sentencee and run single_sentence analyzer: {submitted_text}")

    # Define the shell command to run your rater script
    command = [
        "python3",
        "/app/CEFRJ_annotator/main.py",
        "/app/CEFRJ_annotator/config_text.ini",
        submitted_text
    ]
    return command

class RaterHandler(BaseHTTPRequestHandler):
    def _set_headers(self, status_code=200):
        self.send_response(status_code)
        self.send_header('Content-type', 'text/html')
        self.end_headers()

    def do_GET(self):
        # Respond to GET requests, typically for health checks or a simple welcome page
        self._set_headers(200)
        self.wfile.write(b"Service is running. Use POST to analyze text.")

    def do_POST(self):
        # Set up a fake form to parse the POST data
        form = cgi.FieldStorage(
            fp=self.rfile,
            headers=self.headers,
            environ={'REQUEST_METHOD': 'POST'}
        )
        
        submitted_text = form.getvalue('message')
        
              
       # --- Routing Logic ---
        if self.path == '/api/analyze_sentence':
            # Handle the sentence analysis request
            command = process_sentence(submitted_text)
        
        else:
            # Handle the text analysis request
            command = process_text(submitted_text)
 
        # Execute the command and capture the output
        try:
            result = subprocess.run(command, capture_output=True, text=True, check=True)

            # Check if the process ran successfully
            if result.returncode == 0:
                # Parse the JSON string from stdout into a pandas DataFrame
                json_output = result.stdout
                output_df = pd.read_json(json_output)
        
                # Now, you can safely call .to_html()
                response_html = self.display_one(submitted_text, output_df)
      
        except Exception as e:
            # Prepare an error response with a 500 Internal Server Error status code
            error_traceback = traceback.format_exc()
            self.send_response(500)
            self.send_header('Content-type', 'text/plain; charset=utf-8')
            self.end_headers()
            
            # Display the exception information to the user for debugging
            error_message = f"An error occurred: {e}\n\nTraceback:\n{error_traceback}"
            self.wfile.write(error_message.encode('utf-8'))
            print('error happend error message will be return', error_message)
            return # Exit the function after sending the error response

        # Add the CORS header to allow all origins
        self._set_headers(200)
        self.wfile.write(response_html.encode('utf-8'))
        print("I SENT response_html")

    def display_one(self, input_sentence, output_df):
        # Convert the DataFrame to an HTML table string.
        # The 'to_html' method is perfect for this.
        # 
        # 1. Define the CSS style for the table
        # The 'all' keyword ensures borders are applied to all cells and the table itself.
        border_style = [
            {'selector': 'th', 'props': [('border', '1px solid black')]},
            {'selector': 'td', 'props': [('border', '1px solid black')]},
            {'selector': 'tr', 'props': [('border', '1px solid black')]},
            {'selector': 'table', 'props': [('border-collapse', 'collapse'), ('border', '2px solid black')]}
        ]
        
        # 2. Apply the style and convert to HTML
        styled_html_table = (
            output_df.style
            .set_table_styles(border_style)
            # The 'classes' are set on the Styler object using the set_table_attributes method
            .set_table_attributes('class="table table-striped"') 
            # The .to_html() method is used to output the final HTML.
            # index=False and escape=False are passed directly to this method.
            .to_html(index=False, escape=False)
        )
        #html_table = output_df.to_html(classes='table table-striped', index=False, escape=False)

        # Construct the final HTML content to send back to the browser.
        # We'll use a simple f-string to combine the sentence and the table.
        response_html = f"""
        <h3>Analysis Results</h3>
        <p><strong>Input Sentence:</strong> {input_sentence}</p>
        <h4>Grammatical Expressions:</h4>
        {styled_html_table}
        """
        return response_html

# Start the server
if __name__ == '__main__':
    # Cloud Run provides the port as an environment variable
    port = int(os.environ.get("PORT", 8080))
    # Listen on all network interfaces (0.0.0.0)
    server_address = ('0.0.0.0', port)
    httpd = HTTPServer(server_address, RaterHandler)
    print(f"Starting local server on port 8080...")
    httpd.serve_forever()
