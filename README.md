# Git Insights

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)

Advanced Git repository analytics tool that generates comprehensive reports on commits, contributors, code churn, file hotspots, and development trends. Perfect for project managers, team leads, and developers who want deep insights into their codebase evolution.

## Features

- **📈 Repository Summary**: Overview of commits, contributors, branches, and tags
- **👥 Contributor Analysis**: Detailed statistics on who's contributing what
- **⏰ Commit Frequency**: Activity patterns by date, author, and hour of day
- **🔄 Code Churn**: Track additions, deletions, and net changes
- **🔥 File Hotspots**: Identify most frequently changed files
- **📊 Beautiful Reports**: Color-coded terminal output with visual charts
- **💾 JSON Export**: Save analysis results for further processing
- **⚡ Fast & Lightweight**: Pure Python with Git CLI backend

## Installation

### Prerequisites

- Python 3.7 or higher
- Git installed and accessible in PATH

### Quick Start

```bash
# Clone the repository
git clone https://github.com/Wasserpuncher/git-insights.git
cd git-insights

# Make executable (Unix/Linux/macOS)
chmod +x git_insights.py

# Run on current repository
./git_insights.py --full
```

### System-wide Installation (Optional)

```bash
# Copy to a directory in your PATH
sudo cp git_insights.py /usr/local/bin/git-insights

# Now use from anywhere
cd ~/my-project
git-insights --full
```

## Usage

### Full Analysis

Run complete analysis with all available metrics:

```bash
python git_insights.py --full
```

### Specific Analyses

**Repository Summary:**
```bash
python git_insights.py --summary
```

**Contributor Statistics:**
```bash
python git_insights.py --contributors
```

**Commit Frequency (last 30 days):**
```bash
python git_insights.py --frequency --days 30
```

**Code Churn Analysis:**
```bash
python git_insights.py --churn --limit 100
```

**File Hotspots:**
```bash
python git_insights.py --hotspots --days 90
```

### Analyze Different Repository

```bash
# Analyze a specific repository
python git_insights.py --repo /path/to/repo --full

# Short form
python git_insights.py -r ../other-project -f
```

### Export Results

```bash
# Export full analysis to JSON
python git_insights.py --full --export report.json

# Export specific analysis
python git_insights.py --contributors --export contributors.json
```

## Report Examples

### Repository Summary

```
======================================================================
                       REPOSITORY SUMMARY                            
======================================================================

Repository: /home/user/projects/my-app
Total Commits: 1,247
Contributors: 8
Branches: 12
Tags: 15
First Commit: 2024-01-15 14:23:45 +0100
Last Commit: 2026-02-26 18:45:12 +0100
```

### Top Contributors

```
======================================================================
                       TOP CONTRIBUTORS                              
======================================================================

Total Contributors: 8

 1. John Doe <john@example.com>
    234 commits
 2. Jane Smith <jane@example.com>
    189 commits
 3. Bob Johnson <bob@example.com>
    156 commits
```

### Commit Frequency

```
======================================================================
                 COMMIT FREQUENCY (Last 30 days)                    
======================================================================

Total Commits: 87
Average per Day: 2.90

Top Authors (Recent Period)
----------------------------
John Doe                       ████████████████████ 42
Jane Smith                     ████████████ 25
Bob Johnson                    ████████ 20

Activity by Hour of Day
-----------------------
09:00  ████████████████ 15
10:00  ████████████████████████ 22
14:00  ████████████ 12
15:00  ████████████████████ 18
```

### Code Churn

```
======================================================================
                   CODE CHURN (Last 100 commits)                     
======================================================================

Total Additions: 12,456 lines
Total Deletions: 8,234 lines
Net Change: +4,222 lines

Churn by Author
---------------
John Doe                       +5,234 / -2,123 (total: 7,357)
Jane Smith                     +3,456 / -2,890 (total: 6,346)
Bob Johnson                    +2,890 / -2,456 (total: 5,346)
```

### File Hotspots

```
======================================================================
                   FILE HOTSPOTS (Last 30 days)                      
======================================================================

Total Files Changed: 234

 1. ████████████████████████   45 - src/main.py
 2. ████████████████████       38 - src/utils.py
 3. ████████████████           32 - README.md
 4. ██████████████             28 - tests/test_main.py
 5. ████████████               24 - src/config.py
```

## Command-Line Options

```
Options:
  --repo, -r PATH       Path to git repository (default: current directory)
  --full, -f            Run full analysis
  --summary, -s         Show repository summary
  --contributors, -c    Analyze contributors
  --frequency          Analyze commit frequency
  --churn              Analyze code churn
  --hotspots           Analyze file hotspots
  --days, -d N         Number of days for frequency analysis (default: 30)
  --limit, -l N        Limit for commits in churn analysis (default: 100)
  --export, -e FILE    Export results to JSON file
```

## Use Cases

### Project Health Monitoring

```bash
# Weekly team review
python git_insights.py --frequency --days 7 --export weekly-report.json

# Identify code quality issues through churn
python git_insights.py --churn --hotspots --days 30
```

### Onboarding New Team Members

```bash
# Show who to contact for specific areas
python git_insights.py --contributors --hotspots
```

### Sprint/Release Analysis

```bash
# Analyze last sprint (14 days)
python git_insights.py --full --days 14 --export sprint-23.json

# Compare multiple sprints using exported JSON files
```

### Code Review Preparation

```bash
# Identify risky files (changed frequently)
python git_insights.py --hotspots --days 90

# Check recent activity patterns
python git_insights.py --frequency --days 7
```

### Technical Debt Assessment

```bash
# High churn files often indicate technical debt
python git_insights.py --churn --limit 500 --hotspots
```

## JSON Export Format

Exported JSON contains structured data for all requested analyses:

```json
{
  "summary": {
    "repository_path": "/path/to/repo",
    "total_commits": 1247,
    "total_contributors": 8,
    "total_branches": 12,
    "total_tags": 15
  },
  "contributors": {
    "total_contributors": 8,
    "top_contributors": [
      {
        "name": "John Doe",
        "email": "john@example.com",
        "commits": 234
      }
    ]
  },
  "frequency": {
    "total_commits": 87,
    "average_per_day": 2.9,
    "commits_by_date": {},
    "commits_by_author": {},
    "commits_by_hour": {}
  },
  "churn": {
    "total_additions": 12456,
    "total_deletions": 8234,
    "net_change": 4222,
    "churn_by_author": {}
  },
  "hotspots": {
    "hotspots": [["src/main.py", 45]],
    "total_files_changed": 234
  }
}
```

## Performance Notes

- **Small repos (<1000 commits)**: Instant analysis
- **Medium repos (1000-10000 commits)**: 1-5 seconds
- **Large repos (>10000 commits)**: Use `--limit` flag for churn analysis

## Requirements

- Python 3.7+
- Git (command-line tool)
- Works on Linux, macOS, and Windows

## Troubleshooting

**"Not a git repository" error:**
```bash
# Make sure you're in a git repository or use --repo flag
git init  # Initialize if needed
python git_insights.py --repo /path/to/git/repo --full
```

**Slow performance on large repos:**
```bash
# Reduce analysis scope
python git_insights.py --churn --limit 50 --days 30
```

**Git not found:**
```bash
# Make sure git is installed and in PATH
git --version
```

## Contributing

Contributions are welcome! Areas for improvement:

- Additional analysis types (branch patterns, merge statistics)
- Custom report templates
- HTML/PDF report generation
- Diff complexity analysis
- Integration with CI/CD pipelines

## License

MIT License - see LICENSE file for details

## Author

Created by [Wasserpuncher](https://github.com/Wasserpuncher)

## Roadmap

- [ ] HTML report generation with interactive charts
- [ ] Branch analysis and merge patterns
- [ ] Comparison between different time periods
- [ ] Integration with GitHub/GitLab APIs
- [ ] Custom report templates
- [ ] Diff complexity scoring
- [ ] Team collaboration metrics
- [ ] Automated weekly/monthly reports

---

**Made with ❤️ for teams who care about their code**
