#!/usr/bin/env python3
"""
LaTeX to Markdown Transpiler for Resume
Converts resume .tex file to markdown format
"""

import re
import sys
from pathlib import Path


class TexToMarkdownTranspiler:
    def __init__(self, tex_file):
        self.tex_file = tex_file
        self.content = ""
        self.output = []

    def read_file(self):
        """Read the LaTeX file"""
        with open(self.tex_file, 'r', encoding='utf-8') as f:
            self.content = f.read()

    def clean_latex_commands(self, text):
        """Remove or convert common LaTeX commands"""
        # Remove comments (but not escaped %)
        text = re.sub(r'(?<!\\)%.*$', '', text, flags=re.MULTILINE)

        # Convert LaTeX formatting
        text = re.sub(r'\\textbf\{([^}]+)\}', r'**\1**', text)
        text = re.sub(r'\\textit\{([^}]+)\}', r'*\1*', text)
        text = re.sub(r'\\href\{([^}]+)\}\{([^}]+)\}', r'[\2](\1)', text)
        text = re.sub(r'\\large\s+', '', text)
        text = re.sub(r'\\Large\s+', '', text)
        text = re.sub(r'\\small\s+', '', text)
        text = re.sub(r'\\scshape\s+', '', text)

        # Remove LaTeX spacing commands
        text = re.sub(r'\\vspace\{[^}]+\}', '', text)
        text = re.sub(r'\\hspace\{[^}]+\}', '', text)

        # Clean up escaped special characters - do this BEFORE the regex that removes backslashes
        text = text.replace(r'\&', '&')
        text = text.replace(r'\$', '$')
        text = text.replace(r'\%', '%')
        text = text.replace(r'\#', '#')
        text = text.replace(r'\_', '_')
        text = text.replace(r'\{', '{')
        text = text.replace(r'\}', '}')
        text = text.replace('--', '-')

        # Remove any remaining single backslashes before common special characters
        # This should run AFTER explicit replacements above
        text = re.sub(r'\\(?=[&$%#_{}~^\\])', '', text)

        return text.strip()

    def extract_section_content(self, section_name):
        """Extract content from a specific section"""
        pattern = rf'\\section\{{{section_name}\}}(.*?)(?=\\section|\\end\{{document\}}|$)'
        match = re.search(pattern, self.content, re.DOTALL)
        return match.group(1) if match else ""

    def parse_heading(self):
        """Parse the document heading/contact info"""
        # Find the heading section after \begin{document}
        doc_start = self.content.find(r'\begin{document}')
        if doc_start == -1:
            return

        # Look for the heading section with flexible comment format
        heading_pattern = r'%+[-\s]*HEADING[-\s]*\n\\begin\{tabular\*\}.*?\\end\{tabular\*\}'
        match = re.search(heading_pattern, self.content[doc_start:], re.DOTALL | re.IGNORECASE)

        if not match:
            return

        heading_text = match.group(0)

        # Extract name - try multiple patterns
        name = None
        name_patterns = [
            r'\\textbf\{\\href\{[^}]+\}\{\\Large\s+([^}]+)\}\}',
            r'\\Large\s+([A-Z][a-zA-Z\s]+)(?=\})',
        ]
        for pattern in name_patterns:
            name_match = re.search(pattern, heading_text)
            if name_match:
                name = name_match.group(1).strip()
                break

        if name:
            self.output.append(f"# {name}\n\n")

        contact_info = []

        # Extract email
        email_match = re.search(r'\\href\{mailto:([^}]+)\}\{[^}]+\}', heading_text)
        if email_match:
            email = email_match.group(1)
            contact_info.append(f"📧 [{email}](mailto:{email})")

        # Extract phone
        phone_match = re.search(r'\\href\{tel:([^}]+)\}\{([^}]+)\}', heading_text)
        if phone_match:
            phone = phone_match.group(2)
            contact_info.append(f"📱 {phone}")

        # Extract LinkedIn
        linkedin_match = re.search(r'\\href\{(https://www\.linkedin\.com/[^}]+)\}\{([^}]+)\}', heading_text)
        if linkedin_match:
            url = linkedin_match.group(1)
            text = linkedin_match.group(2)
            contact_info.append(f"🔗 [LinkedIn]({url})")

        # Extract blog/website (non-linkedin https, and not containing \Large)
        blog_pattern = r'\\href\{(https://(?!www\.linkedin)[^}]+)\}\{([^}]+)\}'
        for blog_match in re.finditer(blog_pattern, heading_text):
            url = blog_match.group(1)
            text = blog_match.group(2)
            # Skip if text contains LaTeX commands like \Large
            if not re.search(r'\\[A-Za-z]+', text):
                contact_info.append(f"🌐 [{text}]({url})")
                break

        # Extract location - look for plain text after & that isn't a command
        lines = heading_text.split('\\\\')
        for line in lines:
            if '&' in line and 'href' not in line.split('&')[1]:
                parts = line.split('&')
                if len(parts) >= 2:
                    right_part = parts[1].strip()
                    if not re.search(r'\\href|Email:|Mobile:', right_part):
                        location = self.clean_latex_commands(right_part)
                        if location and len(location) > 2:
                            contact_info.append(f"📍 {location}")
                            break

        # Output contact information
        if contact_info:
            self.output.append(" | ".join(contact_info))
            self.output.append("\n\n---\n\n")

    def parse_summary(self):
        """Parse the Summary section"""
        summary_content = self.extract_section_content("Summary")
        if not summary_content:
            return

        self.output.append("## Summary\n\n")

        # Extract bullet points
        items = re.findall(r'\\small\{\\item\{([^}]+)\}\}', summary_content, re.DOTALL)

        for item in items:
            cleaned = self.clean_latex_commands(item)
            cleaned = cleaned.replace('\n', ' ').strip()
            cleaned = re.sub(r'\s+', ' ', cleaned)
            self.output.append(f"- {cleaned}\n\n")

        self.output.append("---\n\n")

    def parse_experience(self):
        """Parse the Experience section"""
        experience_content = self.extract_section_content("Experience")
        if not experience_content:
            return

        self.output.append("## Experience\n\n")

        # Find all job entries
        job_pattern = r'\\resumeSubheading\s*\{([^}]+)\}\{([^}]+)\}\s*\{([^}]+)\}\{([^}]+)\}'
        jobs = re.finditer(job_pattern, experience_content)

        for job in jobs:
            company = self.clean_latex_commands(job.group(1))
            location = self.clean_latex_commands(job.group(2))
            title = self.clean_latex_commands(job.group(3))
            dates = self.clean_latex_commands(job.group(4))

            self.output.append(f"### **{company}** | {location}\n")
            self.output.append(f"**{title}** | {dates}\n\n")

            # Find items for this job
            start_pos = job.end()
            next_job = re.search(r'\\resumeSubheading', experience_content[start_pos:])
            end_pos = start_pos + next_job.start() if next_job else len(experience_content)

            job_content = experience_content[start_pos:end_pos]

            # Extract resume items
            item_pattern = r'\\resumeItem\{([^}]+)\}\s*\{([^}]+)\}'
            items = re.finditer(item_pattern, job_content, re.DOTALL)

            for item in items:
                item_title = self.clean_latex_commands(item.group(1))
                item_desc = self.clean_latex_commands(item.group(2))
                item_desc = item_desc.replace('\n', ' ').strip()
                item_desc = re.sub(r'\s+', ' ', item_desc)

                self.output.append(f"- **{item_title}**: {item_desc}\n\n")

        self.output.append("---\n\n")

    def parse_projects(self):
        """Parse the Projects section"""
        projects_content = self.extract_section_content("Projects")
        if not projects_content:
            return

        self.output.append("## Projects\n\n")

        # Extract project items
        item_pattern = r'\\resumeSubItem\{([^}]+)\}\s*\{([^}]+)\}'
        items = re.finditer(item_pattern, projects_content, re.DOTALL)

        for item in items:
            title = self.clean_latex_commands(item.group(1))
            description = self.clean_latex_commands(item.group(2))
            description = description.replace('\n', ' ').strip()
            description = re.sub(r'\s+', ' ', description)

            self.output.append(f"- **{title}**: {description}\n\n")

        self.output.append("---\n\n")

    def parse_education(self):
        """Parse the Education section"""
        education_content = self.extract_section_content("Education")
        if not education_content:
            return

        self.output.append("## Education\n\n")

        # Find education entries
        edu_pattern = r'\\resumeSubheading\s*\{([^}]+)\}\{([^}]+)\}\s*\{([^}]+)\}\{([^}]+)\}'
        entries = re.finditer(edu_pattern, education_content)

        for entry in entries:
            institution = self.clean_latex_commands(entry.group(1))
            location = self.clean_latex_commands(entry.group(2))
            degree = self.clean_latex_commands(entry.group(3))
            dates = self.clean_latex_commands(entry.group(4))

            self.output.append(f"**{institution}** | {location}  \n")
            self.output.append(f"{degree} | {dates}\n\n")

        self.output.append("---\n\n")

    def parse_skills(self):
        """Parse the Skills section if present and not commented out"""
        # Check if Skills section exists and is not commented out
        skills_pattern = r'^[^%]*\\section\{Skills\}'
        if not re.search(skills_pattern, self.content, re.MULTILINE):
            return

        skills_content = self.extract_section_content("Skills")
        if not skills_content:
            return

        self.output.append("## Skills\n\n")

        # Extract skill items
        item_pattern = r'\\textbf\{([^}]+)\}\{:\s*([^}]+)\}'
        items = re.findall(item_pattern, skills_content)

        for category, skills in items:
            category = self.clean_latex_commands(category)
            skills = self.clean_latex_commands(skills)
            self.output.append(f"**{category}**: {skills}  \n")

        self.output.append("\n")

    def transpile(self):
        """Main transpilation method"""
        self.read_file()

        self.parse_heading()
        self.parse_summary()
        self.parse_experience()
        self.parse_projects()
        self.parse_education()
        self.parse_skills()

        # Add footer
        from datetime import datetime
        self.output.append(f"\n---\n\n*Last updated: {datetime.now().strftime('%B %Y')}*\n")

        return ''.join(self.output)

    def save_to_file(self, output_file):
        """Save the markdown output to a file"""
        markdown_content = self.transpile()
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        print(f"✓ Markdown file generated: {output_file}")


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 tex_to_md.py <input.tex> [output.md]")
        sys.exit(1)

    input_file = sys.argv[1]

    # Determine output file
    if len(sys.argv) >= 3:
        output_file = sys.argv[2]
    else:
        # Replace .tex extension with .md
        output_file = str(Path(input_file).with_suffix('.md'))

    # Check if input file exists
    if not Path(input_file).exists():
        print(f"Error: Input file '{input_file}' not found")
        sys.exit(1)

    # Create transpiler and convert
    transpiler = TexToMarkdownTranspiler(input_file)
    transpiler.save_to_file(output_file)


if __name__ == "__main__":
    main()
