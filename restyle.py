import sys
import re

def update_css(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()

    # Ensure css/style.css link is present
    css_link = '<link rel="stylesheet" href="css/style.css">'
    if css_link not in text:
        text = text.replace(
            '<link href="https://fonts.googleapis.com',
            css_link + '\n    <link href="https://fonts.googleapis.com',
            1
        )

    new_css = """\
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
      :root {
          --primary-blue: #0ea5e9;
          --primary-hover: #0284c7;
          --text-dark: #1e293b;
          --text-muted: #64748b;
          --border-color: #e2e8f0;
          --bg-gray: #f8fafc;
          --google-btn-hover: #f1f5f9;
      }

      body {
          font-family: 'Inter', sans-serif;
          background-color: var(--bg-gray);
          color: var(--text-dark);
      }

      /* Base Layout */
      .admin-header {
        background: #ffffff;
        color: var(--text-dark);
        padding: 30px 0;
        border-bottom: 1px solid var(--border-color);
        margin-bottom: 0px;
      }
      .admin-header h1 { font-weight: 700; font-size: 2rem; margin-bottom: 0.5rem; }
      .admin-header small { color: var(--text-muted); }
      .admin-header .btn-outline-light { color: var(--text-dark); border-color: var(--border-color); }
      .admin-header .btn-outline-light:hover { background-color: var(--bg-gray); color: var(--primary-blue); border-color: var(--border-color); }

      /* Navbar */
      .navbar { background-color: #ffffff !important; box-shadow: 0 1px 3px rgba(0,0,0,0.05); border-bottom: 1px solid var(--border-color); padding: 0; }
      .navbar-nav .nav-link { color: var(--text-muted) !important; font-weight: 500; padding: 16px 20px; font-size: 0.9rem; border-bottom: 2px solid transparent; }
      .navbar-nav .nav-link:hover, .navbar-nav .nav-link.active { color: var(--primary-blue) !important; background-color: transparent; border-bottom: 2px solid var(--primary-blue); border-radius: 0; }

      /* Cards */
      .stats-card, .subject-card, .filter-section { background: #ffffff; border-radius: 8px; padding: 24px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); border: 1px solid var(--border-color); margin-bottom: 24px; transition: transform 0.2s, box-shadow 0.2s; }
      .stats-card:hover, .subject-card:hover { transform: translateY(-2px); box-shadow: 0 4px 6px rgba(0,0,0,0.05); }
      .stats-card.border-left { border-left: none; }
      .subject-card { border-left: none; }
      .stats-number { font-size: 2.5rem; font-weight: 700; color: var(--text-dark); }
      .text-muted { color: var(--text-muted) !important; font-size: 0.9rem; font-weight: 500; }
      .action-buttons { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 24px; }

      /* Table */
      .attendance-table { background: #ffffff; border-radius: 8px; overflow: hidden; border: 1px solid var(--border-color); }
      .table { margin-bottom: 0; }
      .table-dark { background-color: #ffffff; color: var(--text-dark); }
      .table-dark th { background-color: var(--bg-gray); color: var(--text-muted); font-weight: 600; border-bottom: 1px solid var(--border-color); padding: 12px 16px; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.5px; }
      .table td { padding: 16px; vertical-align: middle; font-size: 0.95rem; border-bottom: 1px solid var(--border-color); }

      /* Badges */
      .badge, .present-badge, .absent-badge, .not-marked-badge { padding: 6px 10px; border-radius: 4px; font-weight: 600; font-size: 0.75rem; }
      .bg-success { background-color: #10b981 !important; color: white; }
      .bg-danger { background-color: #ef4444 !important; color: white; }
      .bg-info { background-color: var(--primary-blue) !important; color: white; }
      .bg-warning { background-color: #f59e0b !important; color: white; }
      .bg-primary { background-color: var(--primary-blue) !important; }

      /* Buttons */
      .btn-primary { background-color: var(--primary-blue); border: none; font-weight: 500; padding: 8px 16px; border-radius: 4px; }
      .btn-primary:hover { background-color: var(--primary-hover); }
      .btn-info { background-color: white; border: 1px solid var(--border-color); color: var(--text-dark); font-weight: 500; }
      .btn-info:hover { background-color: var(--bg-gray); color: var(--text-dark); }

      /* Progress */
      .progress { background-color: var(--bg-gray); border-radius: 4px; height: 8px; overflow: hidden; }
      .progress-bar { background-color: var(--primary-blue); }

      /* Sections */
      .section-content { display: none; padding-top: 32px; }
      .section-content.active { display: block; animation: fadeIn 0.3s ease; }
      @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }

      /* Forms */
      .form-control, .form-select { border: 1px solid var(--border-color); border-radius: 4px; padding: 10px 14px; font-size: 0.95rem; color: var(--text-dark); }
      .form-control:focus, .form-select:focus { border-color: var(--primary-blue); box-shadow: 0 0 0 3px rgba(14,165,233,0.1); }
      .form-label { font-weight: 500; color: var(--text-dark); margin-bottom: 8px; font-size: 0.9rem; }

      /* Range Slider — cross-browser */
      .slider-styled {
        -webkit-appearance: none;
        appearance: none;          /* standard property for compatibility */
        width: 100%; height: 8px; border-radius: 5px;
        background: rgba(255,255,255,0.2); outline: none; margin: 15px 0;
      }
      .slider-styled::-webkit-slider-thumb {
        -webkit-appearance: none;
        appearance: none;          /* standard property for compatibility */
        width: 18px; height: 18px; border-radius: 50%;
        background: #38bdf8; cursor: pointer; transition: transform 0.1s;
      }
      .slider-styled::-moz-range-thumb {
        width: 18px; height: 18px; border-radius: 50%;
        background: #38bdf8; cursor: pointer; border: none; transition: transform 0.1s;
      }
      .slider-styled::-webkit-slider-thumb:hover,
      .slider-styled::-moz-range-thumb:hover { transform: scale(1.3); }

      /* Footer */
      .admin-footer { background: white; color: var(--text-muted); border-top: 1px solid var(--border-color); padding: 40px 0 20px; margin-top: 60px; font-size: 0.9rem; }
      .footer-title, .footer-subtitle { color: var(--text-dark); font-weight: 600; }
      .footer-links a, .social-link, .bottom-link { color: var(--text-muted); text-decoration: none; }
      .footer-links a:hover, .social-link:hover, .bottom-link:hover { color: var(--primary-blue); }
      .developer-credits { border-top: 1px solid var(--border-color); padding-top: 20px; margin-top: 20px; text-align: center; }
      .developer-name { background: var(--bg-gray); color: var(--text-dark); padding: 4px 12px; border-radius: 12px; border: 1px solid var(--border-color); margin: 0 4px; display: inline-block; }
      .system-stats { display: flex; gap: 10px; flex-direction: column; }
      .stat-item { padding: 10px; border: 1px solid var(--border-color); border-radius: 4px; background: var(--bg-gray); }
      .stat-number { font-weight: bold; color: var(--text-dark); }
      .stat-label { font-size: 0.8rem; }

      /* Premium Reports (student_dashboard) */
      .reports-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 24px; margin-bottom: 24px; }
      .premium-card { background: #ffffff; border-radius: 16px; box-shadow: 0 10px 30px rgba(0,0,0,0.05); border: 1px solid rgba(226,232,240,0.8); padding: 24px; transition: all 0.3s cubic-bezier(0.4,0,0.2,1); }
      .premium-card:hover { transform: translateY(-5px); box-shadow: 0 20px 40px rgba(0,0,0,0.08); }
      .premium-card h5 { font-weight: 700; font-size: 1.1rem; color: var(--text-dark); margin-bottom: 20px; display: flex; align-items: center; gap: 10px; border-bottom: 1.5px solid #f1f5f9; padding-bottom: 12px; }
      .premium-card h5 i { color: var(--primary-blue); }
      .chart-container { position: relative; width: 100%; min-height: 250px; margin: auto; display: flex; justify-content: center; align-items: center; }
      .simulator-container { background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); color: #ffffff; border-radius: 16px; padding: 24px; position: relative; overflow: hidden; }
      .simulator-container::before { content:''; position: absolute; width: 150px; height: 150px; background: rgba(14,165,233,0.15); border-radius: 50%; top: -50px; right: -50px; }
      .simulator-container h5 { color: #ffffff; border-bottom: 1px solid rgba(255,255,255,0.1); }
      .simulator-container h5 i { color: #38bdf8; }
      .simulator-value { font-size: 2.2rem; font-weight: 800; color: #38bdf8; text-align: center; margin: 15px 0 5px 0; text-shadow: 0 0 10px rgba(56,189,248,0.3); }
      .session-table th { font-weight: 600; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.05em; background-color: #f8fafc; border: none; color: var(--text-muted); }
      .session-table td { border-color: #f1f5f9; font-size: 0.9rem; padding: 12px 16px; }
      .session-method { display: flex; align-items: center; gap: 8px; font-weight: 500; }
      .session-badge { font-size: 0.75rem; font-weight: 600; padding: 3px 8px; border-radius: 20px; }
    </style>"""

    # Replace <style>...</style> block with updated new_css
    pattern = re.compile(r'<link href="https://fonts\.googleapis\.com[^>]+>\s*<style>.*?</style>', re.DOTALL)
    if pattern.search(text):
        new_text = pattern.sub(new_css, text)
    else:
        # Fallback: just replace the style block
        pattern2 = re.compile(r'<style>.*?</style>', re.DOTALL)
        if pattern2.search(text):
            new_text = pattern2.sub('<style>' + new_css.split('<style>', 1)[1], text)
        else:
            print(f"Could not find <style> block in {file_path}")
            return

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(new_text)
    print(f"Updated CSS in {file_path}")


update_css("student_dashboard.html")
update_css("admin_dashboard.html")
