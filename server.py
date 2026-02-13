#server.py
import http.server
import socketserver
import multiprocessing
import subprocess
import shutil
import os
import time
import terminal_ui

def watch_and_regenerate(web_dir, interval=2):
    from html_generator import make_index_html
    
    prev_snapshot = set()
    
    while True:
        snapshot = set()
        try:
            for root, dirs, files in os.walk(web_dir):
                # skip hidden dirs
                dirs[:] = [d for d in dirs if not d.startswith('.')]
                
                for name in files:
                    if name != 'index.html':  # don't track the generated file
                        snapshot.add(os.path.join(root, name))
                for name in dirs:
                    snapshot.add(os.path.join(root, name))
            
            if snapshot != prev_snapshot:
                terminal_ui.error("WATCHER", f"File changes detected, regenerating index.html...", "blue", False)
                make_index_html(web_dir)
                prev_snapshot = snapshot
        except Exception as e:
            terminal_ui.error2("WATCHER", f"Error: {{e}}", "red", True)
        
        time.sleep(interval)

def run_server(port):
    
    php_executable = shutil.which("php-cgi")
    
    class NoCacheHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
        def end_headers(self):
            self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
            self.send_header('Pragma', 'no-cache')
            self.send_header('Expires', '0')
            super().end_headers()
        
        def run_php(self, post_data=None):
            if not php_executable:
                self.send_error(500, "PHP not available")
                return
                
            php_file = self.path.lstrip("/").split('?')[0]  # strip query params
            if not os.path.isfile(php_file):
                self.send_error(404, "File not found")
                return
            
            env = os.environ.copy()
            env["SCRIPT_FILENAME"] = php_file
            env["REQUEST_METHOD"] = self.command
            env["REDIRECT_STATUS"] = "200"
            
            if post_data is not None:
                env["CONTENT_LENGTH"] = str(len(post_data))
                env["CONTENT_TYPE"] = self.headers.get("Content-Type", "")
            
            result = subprocess.run(
                [php_executable],
                input=post_data,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=env,
                cwd=os.getcwd()
            )
            
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            output = result.stdout
            
            # split headers from body if present
            if b"\r\n\r\n" in output:
                headers, body = output.split(b"\r\n\r\n", 1)
            else:
                body = output
            self.wfile.write(body)
        
        def do_GET(self):
            if self.path.endswith(".php") and '?raw=' not in self.path:
                self.run_php()
            else:
                super().do_GET()
        
        def do_POST(self):
            if self.path.endswith(".php"):
                content_length = int(self.headers.get("Content-Length", 0))
                post_data = self.rfile.read(content_length)
                self.run_php(post_data)
            else:
                self.send_error(405, "POST not supported for this resource")
    
    with socketserver.TCPServer(("", port), NoCacheHTTPRequestHandler) as httpd:
        httpd.serve_forever()

def start_server(port, webroot=None):
    server_process = multiprocessing.Process(target=run_server, args=(port,))
    server_process.start()
    
    watcher_process = None
    if webroot:
        watcher_process = multiprocessing.Process(target=watch_and_regenerate, args=(webroot,))
        watcher_process.start()
    
    return (server_process, watcher_process)

def stop_server(processes):
    if isinstance(processes, tuple):
        server_process, watcher_process = processes
        if server_process and server_process.is_alive():
            server_process.terminate()
            server_process.join(timeout=2)
        if watcher_process and watcher_process.is_alive():
            watcher_process.terminate()
            watcher_process.join(timeout=2)
    else:
        # legacy single process
        if processes and processes.is_alive():
            processes.terminate()
            processes.join(timeout=2)