import html.parser
import sys

class HTMLChecker(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.errors = []
        
        self.void_elements = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    def handle_starttag(self, tag, attrs):
        if tag not in self.void_elements:
            self.tags.append((tag, self.getpos()))

    def handle_endtag(self, tag):
        if tag in self.void_elements:
            return
        
        if not self.tags:
            self.errors.append(f"Line {self.getpos()[0]}: Unexpected closing tag </{tag}> (no tags are currently open)")
            return
        
        expected_tag, pos = self.tags.pop()
        if expected_tag != tag:
            self.errors.append(f"Line {self.getpos()[0]}: Mismatched closing tag </{tag}>. Expected </{expected_tag}> from line {pos[0]}")
            # Try to recover by assuming the missing tag is just unclosed, rather than incorrectly closed.
            # Pop until we find it
            found = False
            for i in range(len(self.tags)-1, -1, -1):
                if self.tags[i][0] == tag:
                    self.tags = self.tags[:i]
                    found = True
                    break
            if not found:
                # if not found, put it back
                self.tags.append((expected_tag, pos))

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

checker = HTMLChecker()
checker.feed(content)

if checker.errors:
    print("Errors found:")
    for err in checker.errors:
        print(err)
else:
    print("No structural HTML errors found.")

if checker.tags:
    print("Unclosed tags:")
    for tag, pos in checker.tags:
        if tag != "html" and tag != "body": # Ignore document tags if they appear unclosed
            print(f"<{tag}> opened at line {pos[0]} is unclosed")

