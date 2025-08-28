# gui.py - Modern GUI for Code Analyzer
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QTextEdit, QPushButton, QFileDialog, QTabWidget, 
                             QProgressBar, QComboBox, QGroupBox, QScrollArea, QTableWidget,
                             QTableWidgetItem, QHeaderView, QMessageBox)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QIcon
import sys
import os
from logic import CodeAnalyzerML, process_file, analyze_folder

class AnalysisThread(QThread):
    """Thread for running analysis tasks"""
    analysis_complete = pyqtSignal(dict)
    progress_update = pyqtSignal(int, str)
    
    def __init__(self, analyzer, mode, path=None, code=None):
        super().__init__()
        self.analyzer = analyzer
        self.mode = mode  # 'file', 'folder', or 'code'
        self.path = path
        self.code = code
        
    def run(self):
        try:
            if self.mode == 'code':
                self.progress_update.emit(10, "Analyzing code...")
                ai_prob, human_prob, automation, style, metrics = self.analyzer.analyze_code(self.code, verbose=False)
                result = {
                    "File": "Pasted Code",
                    "AI Probability (%)": ai_prob,
                    "Human Probability (%)": human_prob,
                    "Automation Level": automation,
                    "Code Style": style,
                    **metrics
                }
                self.progress_update.emit(100, "Analysis complete!")
                self.analysis_complete.emit(result)
                
            elif self.mode == 'file':
                self.progress_update.emit(20, "Processing file...")
                result = process_file(self.path, self.analyzer)
                if result:
                    self.progress_update.emit(100, "File analysis complete!")
                    self.analysis_complete.emit(result)
                else:
                    self.progress_update.emit(0, "File analysis failed!")
                    
            elif self.mode == 'folder':
                self.progress_update.emit(30, "Analyzing folder...")
                result = analyze_folder(self.path, self.analyzer)
                if result:
                    self.progress_update.emit(100, "Folder analysis complete!")
                    self.analysis_complete.emit({"folder_result": result})
                else:
                    self.progress_update.emit(0, "Folder analysis failed!")
                    
        except Exception as e:
            self.progress_update.emit(0, f"Error: {str(e)}")

class CodeAnalyzerGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.analyzer = CodeAnalyzerML()
        self.initUI()
        self.setWindowTitle("Code Analyzer")
        self.setWindowIcon(QIcon("icon.png"))  # You should provide an icon file
        
    def initUI(self):
        """Initialize the main UI components"""
        self.setGeometry(100, 100, 900, 700)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #2c3e50;
            }
            QGroupBox {
                background-color: #34495e;
                border: 2px solid #3498db;
                border-radius: 5px;
                margin-top: 10px;
                color: #ecf0f1;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px;
                color: #3498db;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #1a5276;
            }
            QTextEdit, QComboBox {
                background-color: #ecf0f1;
                border: 1px solid #bdc3c7;
                border-radius: 4px;
                padding: 5px;
            }
            QLabel {
                color: #ecf0f1;
            }
            QProgressBar {
                border: 1px solid #34495e;
                border-radius: 3px;
                text-align: center;
                color: #ecf0f1;
            }
            QProgressBar::chunk {
                background-color: #3498db;
                width: 10px;
            }
            QTableWidget {
                background-color: #ecf0f1;
                border: 1px solid #bdc3c7;
                color: #2c3e50;
                gridline-color: #bdc3c7;
            }
            QHeaderView::section {
                background-color: #3498db;
                color: white;
                padding: 4px;
                border: none;
            }
        """)
        
        # Central widget and main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Header
        header = QLabel("Code Analyzer")
        header.setFont(QFont("Arial", 20, QFont.Bold))
        header.setAlignment(Qt.AlignCenter)
        header.setStyleSheet("color: #3498db; margin-bottom: 20px;")
        main_layout.addWidget(header)
        
        # Tab widget for different modes
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabBar::tab {
                background: #34495e;
                color: #ecf0f1;
                padding: 8px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
            }
            QTabBar::tab:selected {
                background: #3498db;
                color: white;
            }
            QTabWidget::pane {
                border: 1px solid #3498db;
                border-radius: 0 4px 4px 4px;
                background: #34495e;
            }
        """)
        
        # Create tabs
        self.create_code_tab()
        self.create_file_tab()
        self.create_folder_tab()
        self.create_results_tab()
        
        main_layout.addWidget(self.tabs)
        
        # Status bar
        self.status_bar = self.statusBar()
        self.status_bar.setStyleSheet("color: #ecf0f1; background-color: #34495e;")
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        main_layout.addWidget(self.progress_bar)
        
    def create_code_tab(self):
        """Create the tab for pasting code"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Code input group
        code_group = QGroupBox("Paste Your Code")
        code_layout = QVBoxLayout()
        
        self.code_edit = QTextEdit()
        self.code_edit.setPlaceholderText("Paste your code here...")
        self.code_edit.setFont(QFont("Consolas", 10))
        code_layout.addWidget(self.code_edit)
        
        analyze_btn = QPushButton("Analyze Code")
        analyze_btn.clicked.connect(self.analyze_pasted_code)
        code_layout.addWidget(analyze_btn, alignment=Qt.AlignRight)
        
        code_group.setLayout(code_layout)
        layout.addWidget(code_group)
        
        # Results placeholder
        self.code_results_group = QGroupBox("Analysis Results")
        self.code_results_layout = QVBoxLayout()
        self.code_results_group.setLayout(self.code_results_layout)
        self.code_results_group.setVisible(False)
        layout.addWidget(self.code_results_group)
        
        self.tabs.addTab(tab, "Paste Code")
        
    def create_file_tab(self):
        """Create the tab for file analysis"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # File selection group
        file_group = QGroupBox("Select File")
        file_layout = QVBoxLayout()
        
        self.file_path_label = QLabel("No file selected")
        self.file_path_label.setWordWrap(True)
        file_layout.addWidget(self.file_path_label)
        
        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self.select_file)
        file_layout.addWidget(browse_btn)
        
        analyze_file_btn = QPushButton("Analyze File")
        analyze_file_btn.clicked.connect(self.analyze_selected_file)
        file_layout.addWidget(analyze_file_btn, alignment=Qt.AlignRight)
        
        file_group.setLayout(file_layout)
        layout.addWidget(file_group)
        
        # File results placeholder
        self.file_results_group = QGroupBox("File Analysis Results")
        self.file_results_layout = QVBoxLayout()
        self.file_results_group.setLayout(self.file_results_layout)
        self.file_results_group.setVisible(False)
        layout.addWidget(self.file_results_group)
        
        self.tabs.addTab(tab, "File Analysis")
        
    def create_folder_tab(self):
        """Create the tab for folder analysis"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Folder selection group
        folder_group = QGroupBox("Select Folder")
        folder_layout = QVBoxLayout()
        
        self.folder_path_label = QLabel("No folder selected")
        self.folder_path_label.setWordWrap(True)
        folder_layout.addWidget(self.folder_path_label)
        
        browse_folder_btn = QPushButton("Browse...")
        browse_folder_btn.clicked.connect(self.select_folder)
        folder_layout.addWidget(browse_folder_btn)
        
        analyze_folder_btn = QPushButton("Analyze Folder")
        analyze_folder_btn.clicked.connect(self.analyze_selected_folder)
        folder_layout.addWidget(analyze_folder_btn, alignment=Qt.AlignRight)
        
        folder_group.setLayout(folder_layout)
        layout.addWidget(folder_group)
        
        # Folder results placeholder
        self.folder_results_group = QGroupBox("Folder Analysis Results")
        self.folder_results_layout = QVBoxLayout()
        self.folder_results_group.setLayout(self.folder_results_layout)
        self.folder_results_group.setVisible(False)
        layout.addWidget(self.folder_results_group)
        
        self.tabs.addTab(tab, "Folder Analysis")
        
    def create_results_tab(self):
        """Create the tab for viewing detailed results"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # Results table
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(8)
        self.results_table.setHorizontalHeaderLabels([
            "File", "AI %", "Human %", "Automation", "Style", 
            "Lines", "Comments", "Functions"
        ])
        self.results_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.results_table.verticalHeader().setVisible(False)
        self.results_table.setEditTriggers(QTableWidget.NoEditTriggers)
        
        layout.addWidget(self.results_table)
        
        # Metrics table
        self.metrics_table = QTableWidget()
        self.metrics_table.setColumnCount(2)
        self.metrics_table.setHorizontalHeaderLabels(["Metric", "Value"])
        self.metrics_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.metrics_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.metrics_table.verticalHeader().setVisible(False)
        self.metrics_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.metrics_table.setVisible(False)
        
        layout.addWidget(self.metrics_table)
        
        self.tabs.addTab(tab, "Detailed Results")
        
    def select_file(self):
        """Open file dialog to select a file"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Code File", "", 
            "Code Files (*.py *.js *.java *.cpp *.php *.c *.h *.cs *.go);;All Files (*)"
        )
        if file_path:
            self.file_path_label.setText(file_path)
            
    def select_folder(self):
        """Open file dialog to select a folder"""
        folder_path = QFileDialog.getExistingDirectory(self, "Select Folder")
        if folder_path:
            self.folder_path_label.setText(folder_path)
            
    def analyze_pasted_code(self):
        """Analyze the pasted code"""
        code = self.code_edit.toPlainText().strip()
        if not code:
            QMessageBox.warning(self, "Warning", "Please paste some code first!")
            return
            
        self.start_analysis('code', code=code)
        
    def analyze_selected_file(self):
        """Analyze the selected file"""
        file_path = self.file_path_label.text()
        if not file_path or file_path == "No file selected":
            QMessageBox.warning(self, "Warning", "Please select a file first!")
            return
            
        self.start_analysis('file', path=file_path)
        
    def analyze_selected_folder(self):
        """Analyze the selected folder"""
        folder_path = self.folder_path_label.text()
        if not folder_path or folder_path == "No folder selected":
            QMessageBox.warning(self, "Warning", "Please select a folder first!")
            return
            
        self.start_analysis('folder', path=folder_path)
        
    def start_analysis(self, mode, path=None, code=None):
        """Start the analysis in a separate thread"""
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        self.thread = AnalysisThread(self.analyzer, mode, path, code)
        self.thread.progress_update.connect(self.update_progress)
        self.thread.analysis_complete.connect(self.display_results)
        self.thread.start()
        
    def update_progress(self, value, message):
        """Update progress bar and status"""
        self.progress_bar.setValue(value)
        self.status_bar.showMessage(message)
        
        if value >= 100 or value <= 0:
            self.progress_bar.setVisible(False)
            
    def display_results(self, results):
        """Display the analysis results"""
        if 'folder_result' in results:
            self.display_folder_results(results['folder_result'])
        else:
            self.display_file_results(results)
            
    def display_file_results(self, result):
        """Display results for file/code analysis"""
        # Clear previous results
        self.clear_layout(self.code_results_layout)
        self.clear_layout(self.file_results_layout)
    
    # Create results display
        results_layout = self.code_results_layout if self.tabs.currentIndex() == 0 else self.file_results_layout
        results_group = self.code_results_group if self.tabs.currentIndex() == 0 else self.file_results_group
    
    # Summary section
        summary_group = QGroupBox("Summary")
        summary_layout = QVBoxLayout()
    
    # AI/Human probability with color coding
        ai_prob = result.get("AI Probability (%)", 0)
        human_prob = result.get("Human Probability (%)", 0)
    
        ai_label = QLabel(f"AI Probability: {ai_prob:.1f}%")
        ai_label.setStyleSheet(f"color: {self.get_probability_color(ai_prob)}; font-weight: bold;")
    
        human_label = QLabel(f"Human Probability: {human_prob:.1f}%")
        human_label.setStyleSheet(f"color: {self.get_probability_color(human_prob)}; font-weight: bold;")
    
        automation_label = QLabel(f"Automation Level: {result.get('Automation Level', 'N/A')}")
        style_label = QLabel(f"Code Style: {result.get('Code Style', 'N/A')}")
    
        summary_layout.addWidget(ai_label)
        summary_layout.addWidget(human_label)
        summary_layout.addWidget(automation_label)
        summary_layout.addWidget(style_label)
        summary_group.setLayout(summary_layout)
        results_layout.addWidget(summary_group)
    
    # Metrics section
        metrics_group = QGroupBox("Code Metrics")
        metrics_layout = QVBoxLayout()
    
        metrics_table = QTableWidget()
        metrics_table.setColumnCount(2)
        metrics_table.setHorizontalHeaderLabels(["Metric", "Value"])
        metrics_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        metrics_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        metrics_table.verticalHeader().setVisible(False)
        metrics_table.setEditTriggers(QTableWidget.NoEditTriggers)
    
    # Add metrics to table with default values if they don't exist
        metrics = {
            "Total Lines": result.get("Total Lines", "N/A"),
        "Total Comments": result.get("Total Comments", "N/A"),
        "Comment Ratio": f"{result.get('Comment Ratio (%)', 0):.1f}%",
        "Blank Line Ratio": f"{result.get('Blank Line Ratio (%)', 0):.1f}%",
        "Total Functions": result.get("Total Functions", "N/A"),
        "Total Classes": result.get("total_classes", "N/A"),
        "Nested Loops": result.get("nested_loops", "N/A"),
        "Nested Conditionals": result.get("nested_conditionals", "N/A")
    }
    
        metrics_table.setRowCount(len(metrics))
        for i, (key, value) in enumerate(metrics.items()):
            metrics_table.setItem(i, 0, QTableWidgetItem(key))
            metrics_table.setItem(i, 1, QTableWidgetItem(str(value)))
    
        metrics_layout.addWidget(metrics_table)
        metrics_group.setLayout(metrics_layout)
        results_layout.addWidget(metrics_group)
    
        results_group.setVisible(True)
    
    # Update detailed results tab
        self.update_results_table(result)
            
    def display_folder_results(self, result_file):
        """Display results for folder analysis"""
        self.clear_layout(self.folder_results_layout)
        
        # Show success message
        success_label = QLabel(f"Folder analysis complete! Results saved to:\n{result_file}")
        success_label.setWordWrap(True)
        success_label.setStyleSheet("color: #2ecc71; font-weight: bold;")
        self.folder_results_layout.addWidget(success_label)
        
        self.folder_results_group.setVisible(True)
        
    def update_results_table(self, result):
        """Update the detailed results table"""
        self.results_table.setRowCount(1)
    
    # Add main results with default values if they don't exist
        self.results_table.setItem(0, 0, QTableWidgetItem(result.get("File", "Unknown")))
        self.results_table.setItem(0, 1, QTableWidgetItem(f"{result.get('AI Probability (%)', 0):.1f}%"))
        self.results_table.setItem(0, 2, QTableWidgetItem(f"{result.get('Human Probability (%)', 0):.1f}%"))
        self.results_table.setItem(0, 3, QTableWidgetItem(result.get("Automation Level", "N/A")))
        self.results_table.setItem(0, 4, QTableWidgetItem(result.get("Code Style", "N/A")))
        self.results_table.setItem(0, 5, QTableWidgetItem(str(result.get("Total Lines", "N/A"))))
        self.results_table.setItem(0, 6, QTableWidgetItem(str(result.get("Total Comments", "N/A"))))
        self.results_table.setItem(0, 7, QTableWidgetItem(str(result.get("Total Functions", "N/A"))))
    
    # Update metrics table
        if "metrics" in result:
            self.metrics_table.setVisible(True)
            metrics = result["metrics"]
            self.metrics_table.setRowCount(len(metrics))
        
            for i, (key, value) in enumerate(metrics.items()):
                self.metrics_table.setItem(i, 0, QTableWidgetItem(key.replace('_', ' ').title()))
                self.metrics_table.setItem(i, 1, QTableWidgetItem(str(value)))
        else:
            self.metrics_table.setVisible(False)
            
    def get_probability_color(self, value):
        """Get color based on probability value"""
        if value > 70:  # High probability
            return "#e74c3c"  # Red
        elif value > 40:  # Medium probability
            return "#f39c12"  # Orange
        else:  # Low probability
            return "#2ecc71"  # Green
            
    def clear_layout(self, layout):
        """Clear all widgets from a layout"""
        while layout.count():
            child = layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

def main():
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle("Fusion")
    
    # Create and show main window
    window = CodeAnalyzerGUI()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()