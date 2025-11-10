# JobAppAutomation

**Automate your job applications on Workday systems.**

A Python-based tool that automates the repetitive parts of job applications, allowing you to apply to more positions in less time while maintaining accuracy and control.

## 🎯 Current Status: Phase 1 - MVP Foundation Complete

This project is currently in **Phase 1** (Project Setup and Foundation). The core architecture and infrastructure are in place.

### What's Working
- ✅ Project structure and module architecture
- ✅ Configuration management system
- ✅ Browser automation framework (Playwright)
- ✅ Form field detection with multiple strategies
- ✅ Form filling logic for personal info, education, and documents
- ✅ Application flow orchestration
- ✅ Logging and error handling
- ✅ Test framework

### Coming Soon
- ⏳ Phase 2: Browser automation integration testing
- ⏳ Phase 3: Complete form filling implementation
- ⏳ Phase 4: Multi-page navigation
- ⏳ Phase 5: Error handling and robustness
- ⏳ Phase 6: End-to-end testing and documentation

## 📋 Features

### Current MVP Features
- **Automated Form Filling**: Auto-fills personal information (name, email, phone, address)
- **Resume Upload**: Automatically uploads your resume file
- **Education Entry**: Fills in education history
- **Multi-Page Navigation**: Handles multi-page application flows
- **Smart Field Detection**: Uses multiple strategies to find form fields
- **Human-like Behavior**: Adds realistic delays between actions
- **Review Before Submit**: Pauses for manual review before final submission
- **Screenshot Logging**: Captures screenshots at key steps for audit trail
- **Workday Focus**: Optimized for myworkdayjobs.com applications

### Planned Features
- Batch application processing
- AI-powered custom question answering
- Application tracking and status monitoring
- Cover letter generation
- Multi-platform support (Greenhouse, Lever, etc.)

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- pip package manager
- 2GB free disk space (for browser installation)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/zoehu-analytics/JobAppAutomation.git
   cd JobAppAutomation
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv

   # On Windows
   venv\Scripts\activate

   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install Playwright browsers**
   ```bash
   playwright install chromium
   ```

### Configuration

1. **Create your user profile**
   ```bash
   cp config/user_profile.template.json config/user_profile.json
   ```

2. **Edit `config/user_profile.json`** with your information:
   - Personal information (name, email, phone, address)
   - Education history
   - Work experience
   - Path to your resume file
   - Work authorization status
   - Preferences

   **Important**: Make sure your resume file exists at the path you specify!

3. **Validate your configuration** (optional but recommended)
   ```bash
   python apply.py validate-config
   ```

### Usage

**Basic usage:**
```bash
python apply.py --url "https://company.wd5.myworkdayjobs.com/en-US/Career/job/123456"
```

**With options:**
```bash
# Use custom config file
python apply.py --url "JOB_URL" --config path/to/config.json

# Use Firefox instead of Chrome
python apply.py --url "JOB_URL" --browser firefox

# Enable debug logging
python apply.py --url "JOB_URL" --log-level DEBUG
```

**All options:**
```
Options:
  -u, --url TEXT          URL of the job posting (required)
  -c, --config PATH       Path to user profile config [default: config/user_profile.json]
  -b, --browser CHOICE    Browser to use [chromium|firefox|webkit]
  -l, --log-level CHOICE  Logging level [DEBUG|INFO|WARNING|ERROR]
  --headless              Run browser in headless mode
  --help                  Show help message
```

### Workflow

1. **Find a job on Workday** (e.g., company.wd5.myworkdayjobs.com)
2. **Copy the job URL**
3. **Run the automation tool**:
   ```bash
   python apply.py --url "YOUR_JOB_URL"
   ```
4. **The tool will**:
   - Open the browser
   - Navigate to the job posting
   - Click "Apply"
   - Fill out personal information
   - Upload your resume
   - Fill education section
   - Navigate through application pages
   - **Pause at the review page**
5. **Review the application** in the browser window
6. **Manually click "Submit"** when you're satisfied

## 📁 Project Structure

```
JobAppAutomation/
├── src/                          # Source code
│   ├── __init__.py
│   ├── config_manager.py         # Configuration loading and validation
│   ├── browser_controller.py    # Browser automation (Playwright)
│   ├── form_detector.py          # Form field detection
│   ├── form_filler.py            # Form filling logic
│   ├── application_controller.py # Application flow orchestration
│   └── logger.py                 # Logging configuration
├── tests/                        # Test suite
│   ├── __init__.py
│   └── test_config_manager.py
├── config/                       # Configuration files
│   ├── user_profile.template.json
│   └── .gitignore
├── logs/                         # Log files (auto-generated)
├── screenshots/                  # Screenshots (auto-generated)
├── apply.py                      # Main entry point
├── requirements.txt              # Python dependencies
├── pytest.ini                    # Test configuration
├── .gitignore
├── README.md
└── FEASIBILITY_AND_MVP_PLAN.md  # Detailed project plan
```

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_config_manager.py

# Run with verbose output
pytest -v
```

## 📊 Logging

Logs are automatically created in the `logs/` directory with timestamps:

- **Console output**: INFO level and above, with colors
- **Log file**: DEBUG level and above, with detailed information

Example log file: `logs/job_automation_20250110_143022.log`

## 🔍 Screenshots

Screenshots are automatically captured at key steps:

1. `01_job_posting.png` - Initial job posting page
2. `02_after_apply_click.png` - After clicking Apply button
3. `03_personal_info_filled.png` - After filling personal info
4. `04_form_filled.png` - After completing all fields
5. `05_ready_to_submit.png` - At the review page

## ⚙️ Configuration Reference

### User Profile Schema

See `config/user_profile.template.json` for the complete schema with examples.

**Required fields:**
- `personal.first_name`
- `personal.last_name`
- `personal.email`
- `personal.phone`
- `personal.address.city`
- `personal.address.state`
- `personal.address.country`
- `education` (at least one entry)
- `documents.resume_path` (must exist on filesystem)

**Optional fields:**
- Work experience
- LinkedIn profile
- Demographics (can be set to decline)
- Preferences (salary, relocation, etc.)

## 🛠️ Development

### Setting up for development

1. Clone the repo and create a virtual environment (see Installation)

2. Install dev dependencies:
   ```bash
   pip install -r requirements.txt
   pip install pytest pytest-cov black isort flake8
   ```

3. Run tests before making changes:
   ```bash
   pytest
   ```

4. Make your changes

5. Format code:
   ```bash
   black src/ tests/
   isort src/ tests/
   ```

6. Run tests again:
   ```bash
   pytest
   ```

### Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 🐛 Troubleshooting

### Common Issues

**"Config file not found"**
- Make sure you copied `config/user_profile.template.json` to `config/user_profile.json`
- Check that you're running the command from the project root directory

**"Resume file not found"**
- Verify the path in `documents.resume_path` is correct and absolute
- Make sure the file exists at that location

**"Playwright not installed"**
- Run `playwright install chromium`
- Make sure you're in the virtual environment

**"Cannot find Apply button"**
- The tool will pause for 5 seconds - manually click the Apply button
- Some Workday sites have variations; this is expected

**"Fields not filling correctly"**
- This is a known limitation in Phase 1
- Try different job postings to test field detection
- Check logs for detailed error messages

## 📚 Documentation

- **[Feasibility Study & MVP Plan](FEASIBILITY_AND_MVP_PLAN.md)** - Detailed project analysis and implementation plan
- **[API Documentation]** - Coming in Phase 6
- **[User Guide]** - Coming in Phase 6

## ⚖️ Legal & Ethical Considerations

### Important Notes

- ✅ **Use Responsibly**: Only apply to jobs you're genuinely qualified for and interested in
- ✅ **Accuracy Required**: All information submitted must be accurate and truthful
- ✅ **Review Before Submit**: Always review applications before final submission
- ✅ **Respect ToS**: Review and comply with Workday's Terms of Service
- ✅ **Rate Limiting**: The tool includes delays to avoid overwhelming servers

### Disclaimer

This tool is provided for educational and personal use only. Users are responsible for:
- Ensuring all submitted information is accurate
- Complying with all applicable terms of service
- Using the tool ethically and responsibly
- Any consequences of using automated application tools

## 🗺️ Roadmap

### Phase 1: Project Setup ✅ (Current)
- [x] Project structure
- [x] Configuration system
- [x] Browser automation framework
- [x] Form detection and filling
- [x] Basic logging and testing

### Phase 2: Core Browser Automation (Upcoming)
- [ ] Integration testing with real Workday sites
- [ ] Field identification pattern documentation
- [ ] Wait strategies optimization

### Phase 3: Form Filling Logic
- [ ] Enhanced data entry for all field types
- [ ] Multiple education entries
- [ ] Work experience filling

### Phase 4: Multi-Page Navigation
- [ ] Robust page detection
- [ ] Voluntary section handling
- [ ] Review page detection

### Phase 5: Error Handling & Robustness
- [ ] Comprehensive error handling
- [ ] CAPTCHA detection
- [ ] Retry logic
- [ ] Recovery strategies

### Phase 6: Testing & Documentation
- [ ] End-to-end testing
- [ ] User guide
- [ ] Video tutorials
- [ ] Success rate analysis

### Future Enhancements
- Batch processing
- AI question answering
- Application tracking
- Multi-platform support
- Browser extension

## 📞 Support

- **Issues**: https://github.com/zoehu-analytics/JobAppAutomation/issues
- **Discussions**: https://github.com/zoehu-analytics/JobAppAutomation/discussions

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built with [Playwright](https://playwright.dev/) for browser automation
- Inspired by the challenges job seekers face with repetitive applications
- Thanks to the open-source community

---

**Made with ❤️ to help job seekers save time and focus on what matters: preparing for interviews and building relationships.**

**Status**: 🚧 Active Development - Phase 1 Complete
**Version**: 0.1.0
**Last Updated**: 2025-01-10
