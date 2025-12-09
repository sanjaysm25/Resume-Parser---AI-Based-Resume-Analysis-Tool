"""
Resume Parser GUI - Tkinter-based interface for resume parsing and ranking
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import threading
from typing import List, Tuple
from resume_parser import ResumeParser


class ResumeParserGUI:
    """Main GUI application for Resume Parser"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Resume Parser - AI-Based Resume Analysis")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f0f0')
        
        # Initialize parser
        self.parser = ResumeParser()
        self.resume_files = []
        self.job_description = ""
        self.job_keywords = []
        
        # Create UI
        self.create_widgets()
        
    def create_widgets(self):
        """Create and layout all GUI widgets"""
        
        # Title
        title_frame = tk.Frame(self.root, bg='#2c3e50', height=60)
        title_frame.pack(fill=tk.X, padx=0, pady=0)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(
            title_frame,
            text="Resume Parser - AI-Based Resume Analysis",
            font=('Arial', 18, 'bold'),
            fg='white',
            bg='#2c3e50'
        )
        title_label.pack(pady=15)
        
        # Main container
        main_container = tk.Frame(self.root, bg='#f0f0f0')
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel - Job Description
        left_panel = tk.Frame(main_container, bg='white', relief=tk.RAISED, bd=2)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Job Description Section
        job_desc_label = tk.Label(
            left_panel,
            text="Job Description",
            font=('Arial', 12, 'bold'),
            bg='white',
            fg='#2c3e50'
        )
        job_desc_label.pack(pady=(10, 5), anchor='w', padx=10)
        
        # Job description text area
        self.job_desc_text = scrolledtext.ScrolledText(
            left_panel,
            height=15,
            width=40,
            font=('Arial', 10),
            wrap=tk.WORD,
            bg='#fafafa',
            relief=tk.SUNKEN,
            bd=1
        )
        self.job_desc_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Placeholder text
        placeholder = "Paste or type the job description here...\n\nExample:\nWe are looking for a Python Developer with experience in Django, Flask, and SQL. Knowledge of Docker and AWS is a plus."
        self.job_desc_text.insert('1.0', placeholder)
        self.job_desc_text.bind('<FocusIn>', self.clear_placeholder)
        
        # Job description buttons
        job_btn_frame = tk.Frame(left_panel, bg='white')
        job_btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        upload_job_btn = tk.Button(
            job_btn_frame,
            text="Upload Job Description (TXT)",
            command=self.upload_job_description,
            bg='#3498db',
            fg='white',
            font=('Arial', 9),
            relief=tk.RAISED,
            cursor='hand2',
            padx=10,
            pady=5
        )
        upload_job_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        extract_keywords_btn = tk.Button(
            job_btn_frame,
            text="Extract Keywords",
            command=self.extract_keywords,
            bg='#16a085',
            fg='white',
            font=('Arial', 9),
            relief=tk.RAISED,
            cursor='hand2',
            padx=10,
            pady=5
        )
        extract_keywords_btn.pack(side=tk.LEFT)
        
        # Keywords display
        keywords_label = tk.Label(
            left_panel,
            text="Extracted Keywords:",
            font=('Arial', 10, 'bold'),
            bg='white',
            fg='#2c3e50'
        )
        keywords_label.pack(pady=(5, 5), anchor='w', padx=10)
        
        self.keywords_text = tk.Text(
            left_panel,
            height=3,
            width=40,
            font=('Arial', 9),
            bg='#ecf0f1',
            relief=tk.SUNKEN,
            bd=1,
            wrap=tk.WORD
        )
        self.keywords_text.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # Right panel - Resume Upload and Results
        right_panel = tk.Frame(main_container, bg='white', relief=tk.RAISED, bd=2)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        # Resume Upload Section
        resume_label = tk.Label(
            right_panel,
            text="Resume Files",
            font=('Arial', 12, 'bold'),
            bg='white',
            fg='#2c3e50'
        )
        resume_label.pack(pady=(10, 5), anchor='w', padx=10)
        
        # Resume listbox with scrollbar
        listbox_frame = tk.Frame(right_panel, bg='white')
        listbox_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        scrollbar = tk.Scrollbar(listbox_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.resume_listbox = tk.Listbox(
            listbox_frame,
            font=('Arial', 9),
            bg='#fafafa',
            relief=tk.SUNKEN,
            bd=1,
            yscrollcommand=scrollbar.set
        )
        self.resume_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.resume_listbox.yview)
        
        # Resume buttons
        resume_btn_frame = tk.Frame(right_panel, bg='white')
        resume_btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        upload_resume_btn = tk.Button(
            resume_btn_frame,
            text="Upload Resume(s)",
            command=self.upload_resumes,
            bg='#e74c3c',
            fg='white',
            font=('Arial', 9, 'bold'),
            relief=tk.RAISED,
            cursor='hand2',
            padx=15,
            pady=8
        )
        upload_resume_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        remove_resume_btn = tk.Button(
            resume_btn_frame,
            text="Remove Selected",
            command=self.remove_resume,
            bg='#95a5a6',
            fg='white',
            font=('Arial', 9),
            relief=tk.RAISED,
            cursor='hand2',
            padx=10,
            pady=5
        )
        remove_resume_btn.pack(side=tk.LEFT)
        
        # Parse and Rank button
        parse_btn = tk.Button(
            right_panel,
            text="Parse & Rank Resumes",
            command=self.parse_and_rank,
            bg='#27ae60',
            fg='white',
            font=('Arial', 11, 'bold'),
            relief=tk.RAISED,
            cursor='hand2',
            padx=20,
            pady=10
        )
        parse_btn.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # Results Section
        results_label = tk.Label(
            right_panel,
            text="Results",
            font=('Arial', 12, 'bold'),
            bg='white',
            fg='#2c3e50'
        )
        results_label.pack(pady=(5, 5), anchor='w', padx=10)
        
        # Results text area
        self.results_text = scrolledtext.ScrolledText(
            right_panel,
            height=15,
            width=50,
            font=('Arial', 9),
            wrap=tk.WORD,
            bg='#fafafa',
            relief=tk.SUNKEN,
            bd=1
        )
        self.results_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Status bar
        self.status_bar = tk.Label(
            self.root,
            text="Ready",
            bg='#34495e',
            fg='white',
            font=('Arial', 9),
            anchor='w',
            padx=10
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
    def clear_placeholder(self, event):
        """Clear placeholder text when user clicks"""
        if self.job_desc_text.get('1.0', 'end-1c') == "Paste or type the job description here...\n\nExample:\nWe are looking for a Python Developer with experience in Django, Flask, and SQL. Knowledge of Docker and AWS is a plus.":
            self.job_desc_text.delete('1.0', tk.END)
    
    def upload_job_description(self):
        """Upload job description from a text file"""
        file_path = filedialog.askopenfilename(
            title="Select Job Description File",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.job_desc_text.delete('1.0', tk.END)
                self.job_desc_text.insert('1.0', content)
                self.update_status(f"Job description loaded from {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load file: {str(e)}")
    
    def extract_keywords(self):
        """Extract keywords from job description"""
        job_desc = self.job_desc_text.get('1.0', 'end-1c').strip()
        
        if not job_desc or job_desc == "Paste or type the job description here...\n\nExample:\nWe are looking for a Python Developer with experience in Django, Flask, and SQL. Knowledge of Docker and AWS is a plus.":
            messagebox.showwarning("Warning", "Please enter a job description first.")
            return
        
        self.job_description = job_desc
        self.job_keywords = self.parser.extract_keywords_from_job_description(job_desc)
        
        # Display keywords
        self.keywords_text.delete('1.0', tk.END)
        if self.job_keywords:
            keywords_str = ", ".join(self.job_keywords[:20])  # Show first 20
            if len(self.job_keywords) > 20:
                keywords_str += f" ... (+{len(self.job_keywords) - 20} more)"
            self.keywords_text.insert('1.0', keywords_str)
            self.update_status(f"Extracted {len(self.job_keywords)} keywords from job description")
        else:
            self.keywords_text.insert('1.0', "No keywords extracted. Try a more detailed job description.")
            self.update_status("No keywords extracted")
    
    def upload_resumes(self):
        """Upload resume files"""
        file_paths = filedialog.askopenfilenames(
            title="Select Resume Files",
            filetypes=[
                ("PDF files", "*.pdf"),
                ("Word documents", "*.docx *.doc"),
                ("Image files", "*.png *.jpg *.jpeg *.tiff *.bmp"),
                ("All files", "*.*")
            ]
        )
        
        if file_paths:
            for file_path in file_paths:
                if file_path not in self.resume_files:
                    self.resume_files.append(file_path)
                    self.resume_listbox.insert(tk.END, os.path.basename(file_path))
            
            self.update_status(f"Added {len(file_paths)} resume file(s)")
    
    def remove_resume(self):
        """Remove selected resume from list"""
        selection = self.resume_listbox.curselection()
        if selection:
            index = selection[0]
            self.resume_listbox.delete(index)
            self.resume_files.pop(index)
            self.update_status("Resume removed")
        else:
            messagebox.showinfo("Info", "Please select a resume to remove")
    
    def parse_and_rank(self):
        """Parse resumes and rank them based on job description"""
        # Check if job description is provided
        job_desc = self.job_desc_text.get('1.0', 'end-1c').strip()
        if not job_desc or job_desc == "Paste or type the job description here...\n\nExample:\nWe are looking for a Python Developer with experience in Django, Flask, and SQL. Knowledge of Docker and AWS is a plus.":
            messagebox.showwarning("Warning", "Please enter a job description first.")
            return
        
        # Check if resumes are uploaded
        if not self.resume_files:
            messagebox.showwarning("Warning", "Please upload at least one resume file.")
            return
        
        # Extract keywords if not already done
        if not self.job_keywords:
            self.extract_keywords()
        
        if not self.job_keywords:
            messagebox.showwarning("Warning", "Could not extract keywords from job description.")
            return
        
        # Clear results
        self.results_text.delete('1.0', tk.END)
        self.update_status("Parsing resumes... Please wait.")
        
        # Run parsing in a separate thread to prevent GUI freezing
        thread = threading.Thread(target=self._parse_and_rank_thread)
        thread.daemon = True
        thread.start()
    
    def _parse_and_rank_thread(self):
        """Thread function for parsing and ranking"""
        try:
            # Rank resumes
            ranked_resumes = self.parser.rank_resumes(self.resume_files, self.job_keywords)
            
            # Update GUI in main thread
            self.root.after(0, self._display_results, ranked_resumes)
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"An error occurred: {str(e)}"))
            self.root.after(0, lambda: self.update_status("Error occurred during parsing"))
    
    def _display_results(self, ranked_resumes: List[Tuple]):
        """Display parsing results in the results text area"""
        self.results_text.delete('1.0', tk.END)
        
        if not ranked_resumes:
            self.results_text.insert('1.0', "No results to display.")
            self.update_status("No results")
            return
        
        # Format results
        results_output = "=" * 70 + "\n"
        results_output += "RANKED RESUMES (Highest to Lowest Relevance)\n"
        results_output += "=" * 70 + "\n\n"
        
        for rank, (resume_data, score) in enumerate(ranked_resumes, 1):
            results_output += f"\n{'='*70}\n"
            results_output += f"RANK #{rank} | Relevance Score: {score:.2%}\n"
            results_output += f"{'='*70}\n\n"
            
            results_output += f"File: {os.path.basename(resume_data['file_path'])}\n"
            results_output += f"Name: {resume_data.get('name', 'N/A')}\n"
            results_output += f"Email: {resume_data.get('email', 'N/A')}\n"
            results_output += f"Phone: {resume_data.get('phone', 'N/A')}\n\n"
            
            skills = resume_data.get('skills', [])
            if skills:
                results_output += f"Skills ({len(skills)} found):\n"
                results_output += f"  {', '.join(skills[:15])}\n"
                if len(skills) > 15:
                    results_output += f"  ... and {len(skills) - 15} more\n"
                results_output += "\n"
            
            experience = resume_data.get('experience', [])
            if experience:
                results_output += f"Experience ({len(experience)} position(s)):\n"
                for exp in experience[:3]:
                    if exp.get('company'):
                        results_output += f"  - {exp.get('position', 'Position')} at {exp['company']}\n"
                results_output += "\n"
            
            education = resume_data.get('education', [])
            if education:
                results_output += f"Education:\n"
                for edu in education:
                    if edu.get('degree') or edu.get('institution'):
                        results_output += f"  - {edu.get('degree', 'Degree')} from {edu.get('institution', 'Institution')}\n"
                results_output += "\n"
            
            results_output += "\n"
        
        self.results_text.insert('1.0', results_output)
        self.update_status(f"Parsed and ranked {len(ranked_resumes)} resume(s) successfully")
    
    def update_status(self, message: str):
        """Update status bar"""
        self.status_bar.config(text=f"Status: {message}")


def main():
    """Main function to run the GUI application"""
    root = tk.Tk()
    app = ResumeParserGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

