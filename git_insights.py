#!/usr/bin/env python3
"""
Git Insights - Advanced Repository Analytics Tool

Analyze Git repositories and generate comprehensive reports on:
- Commit history and patterns
- Contributor statistics
- Code churn (additions/deletions)
- File hotspots (most changed files)
- Development trends over time
"""

import subprocess
import json
import argparse
import sys
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict, Counter
from typing import Dict, List, Tuple, Any
import re


class Colors:
    """ANSI color codes"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'


class GitRepository:
    """Interface to Git repository"""
    
    def __init__(self, repo_path: str = "."):
        self.repo_path = Path(repo_path).resolve()
        if not self._is_git_repo():
            raise ValueError(f"Not a git repository: {self.repo_path}")
    
    def _is_git_repo(self) -> bool:
        """Check if directory is a git repository"""
        try:
            subprocess.run(
                ["git", "rev-parse", "--git-dir"],
                cwd=self.repo_path,
                check=True,
                capture_output=True
            )
            return True
        except subprocess.CalledProcessError:
            return False
    
    def _run_git_command(self, args: List[str]) -> str:
        """Run git command and return output"""
        try:
            result = subprocess.run(
                ["git"] + args,
                cwd=self.repo_path,
                check=True,
                capture_output=True,
                text=True
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"Git command failed: {e.stderr}")
    
    def get_commits(self, since: str = None, until: str = None, author: str = None) -> List[Dict[str, Any]]:
        """Get commit history"""
        args = ["log", "--all", "--pretty=format:%H|%an|%ae|%ai|%s"]
        
        if since:
            args.append(f"--since={since}")
        if until:
            args.append(f"--until={until}")
        if author:
            args.append(f"--author={author}")
        
        output = self._run_git_command(args)
        if not output:
            return []
        
        commits = []
        for line in output.split('\n'):
            if not line:
                continue
            parts = line.split('|', 4)
            if len(parts) == 5:
                commits.append({
                    'hash': parts[0],
                    'author': parts[1],
                    'email': parts[2],
                    'date': parts[3],
                    'message': parts[4]
                })
        
        return commits
    
    def get_commit_stats(self, commit_hash: str) -> Dict[str, int]:
        """Get additions/deletions for a commit"""
        output = self._run_git_command(["show", "--shortstat", "--format=", commit_hash])
        
        additions = 0
        deletions = 0
        
        match = re.search(r'(\d+) insertion', output)
        if match:
            additions = int(match.group(1))
        
        match = re.search(r'(\d+) deletion', output)
        if match:
            deletions = int(match.group(1))
        
        return {'additions': additions, 'deletions': deletions}
    
    def get_file_changes(self, since: str = None) -> List[Tuple[str, int]]:
        """Get files sorted by number of changes"""
        args = ["log", "--all", "--pretty=format:", "--name-only"]
        
        if since:
            args.append(f"--since={since}")
        
        output = self._run_git_command(args)
        if not output:
            return []
        
        files = [line for line in output.split('\n') if line.strip()]
        file_counts = Counter(files)
        
        return file_counts.most_common()
    
    def get_contributors(self) -> List[Dict[str, Any]]:
        """Get list of contributors with commit counts"""
        output = self._run_git_command(["shortlog", "-sne", "--all"])
        if not output:
            return []
        
        contributors = []
        for line in output.split('\n'):
            if not line:
                continue
            match = re.match(r'\s*(\d+)\s+(.+?)\s+<(.+?)>', line)
            if match:
                contributors.append({
                    'commits': int(match.group(1)),
                    'name': match.group(2),
                    'email': match.group(3)
                })
        
        return contributors
    
    def get_branches(self) -> List[str]:
        """Get list of branches"""
        output = self._run_git_command(["branch", "-a"])
        branches = []
        for line in output.split('\n'):
            branch = line.strip().lstrip('* ').strip()
            if branch and not branch.startswith('remotes/origin/HEAD'):
                branches.append(branch)
        return branches
    
    def get_tags(self) -> List[str]:
        """Get list of tags"""
        output = self._run_git_command(["tag"])
        return [tag for tag in output.split('\n') if tag]


class AnalyticsEngine:
    """Analyze repository data"""
    
    def __init__(self, repo: GitRepository):
        self.repo = repo
    
    def analyze_contributors(self) -> Dict[str, Any]:
        """Analyze contributor statistics"""
        contributors = self.repo.get_contributors()
        commits = self.repo.get_commits()
        
        # Build contributor map
        contributor_map = {c['email']: c for c in contributors}
        
        # Analyze commit patterns
        for commit in commits:
            email = commit['email']
            if email in contributor_map:
                if 'first_commit' not in contributor_map[email]:
                    contributor_map[email]['first_commit'] = commit['date']
                contributor_map[email]['last_commit'] = commit['date']
        
        return {
            'total_contributors': len(contributors),
            'contributors': contributors,
            'top_contributors': contributors[:10]
        }
    
    def analyze_commit_frequency(self, days: int = 30) -> Dict[str, Any]:
        """Analyze commit frequency over time"""
        since = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        commits = self.repo.get_commits(since=since)
        
        # Group by date
        commits_by_date = defaultdict(int)
        commits_by_author = defaultdict(int)
        commits_by_hour = defaultdict(int)
        
        for commit in commits:
            date_obj = datetime.fromisoformat(commit['date'].replace(' ', 'T', 1).rsplit(' ', 1)[0])
            date_str = date_obj.strftime('%Y-%m-%d')
            commits_by_date[date_str] += 1
            commits_by_author[commit['author']] += 1
            commits_by_hour[date_obj.hour] += 1
        
        return {
            'total_commits': len(commits),
            'days_analyzed': days,
            'commits_by_date': dict(sorted(commits_by_date.items())),
            'commits_by_author': dict(sorted(commits_by_author.items(), key=lambda x: x[1], reverse=True)),
            'commits_by_hour': dict(sorted(commits_by_hour.items())),
            'average_per_day': len(commits) / days if days > 0 else 0
        }
    
    def analyze_code_churn(self, limit: int = 100) -> Dict[str, Any]:
        """Analyze code churn (additions/deletions)"""
        commits = self.repo.get_commits()
        
        total_additions = 0
        total_deletions = 0
        churn_by_author = defaultdict(lambda: {'additions': 0, 'deletions': 0})
        
        # Limit analysis to recent commits for performance
        for commit in commits[:limit]:
            stats = self.repo.get_commit_stats(commit['hash'])
            total_additions += stats['additions']
            total_deletions += stats['deletions']
            
            author = commit['author']
            churn_by_author[author]['additions'] += stats['additions']
            churn_by_author[author]['deletions'] += stats['deletions']
        
        return {
            'total_additions': total_additions,
            'total_deletions': total_deletions,
            'net_change': total_additions - total_deletions,
            'commits_analyzed': min(limit, len(commits)),
            'churn_by_author': dict(sorted(
                churn_by_author.items(),
                key=lambda x: x[1]['additions'] + x[1]['deletions'],
                reverse=True
            )[:10])
        }
    
    def analyze_file_hotspots(self, limit: int = 20, days: int = None) -> Dict[str, Any]:
        """Analyze most frequently changed files"""
        since = None
        if days:
            since = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        file_changes = self.repo.get_file_changes(since=since)
        
        return {
            'hotspots': file_changes[:limit],
            'total_files_changed': len(file_changes),
            'days_analyzed': days
        }
    
    def generate_summary(self) -> Dict[str, Any]:
        """Generate overall repository summary"""
        commits = self.repo.get_commits()
        contributors = self.repo.get_contributors()
        branches = self.repo.get_branches()
        tags = self.repo.get_tags()
        
        first_commit_date = commits[-1]['date'] if commits else None
        last_commit_date = commits[0]['date'] if commits else None
        
        return {
            'repository_path': str(self.repo.repo_path),
            'total_commits': len(commits),
            'total_contributors': len(contributors),
            'total_branches': len(branches),
            'total_tags': len(tags),
            'first_commit': first_commit_date,
            'last_commit': last_commit_date
        }


class ReportGenerator:
    """Generate formatted reports"""
    
    @staticmethod
    def print_header(text: str):
        """Print section header"""
        print(f"\n{Colors.BOLD}{Colors.HEADER}{'=' * 70}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.HEADER}{text.center(70)}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.HEADER}{'=' * 70}{Colors.END}\n")
    
    @staticmethod
    def print_subheader(text: str):
        """Print subsection header"""
        print(f"\n{Colors.BOLD}{Colors.CYAN}{text}{Colors.END}")
        print(f"{Colors.CYAN}{'-' * len(text)}{Colors.END}")
    
    @staticmethod
    def print_summary(data: Dict[str, Any]):
        """Print repository summary"""
        ReportGenerator.print_header("REPOSITORY SUMMARY")
        
        print(f"{Colors.BOLD}Repository:{Colors.END} {data['repository_path']}")
        print(f"{Colors.BOLD}Total Commits:{Colors.END} {data['total_commits']:,}")
        print(f"{Colors.BOLD}Contributors:{Colors.END} {data['total_contributors']}")
        print(f"{Colors.BOLD}Branches:{Colors.END} {data['total_branches']}")
        print(f"{Colors.BOLD}Tags:{Colors.END} {data['total_tags']}")
        
        if data['first_commit']:
            print(f"{Colors.BOLD}First Commit:{Colors.END} {data['first_commit']}")
        if data['last_commit']:
            print(f"{Colors.BOLD}Last Commit:{Colors.END} {data['last_commit']}")
    
    @staticmethod
    def print_contributors(data: Dict[str, Any]):
        """Print contributor statistics"""
        ReportGenerator.print_header("TOP CONTRIBUTORS")
        
        print(f"Total Contributors: {Colors.BOLD}{data['total_contributors']}{Colors.END}\n")
        
        for i, contributor in enumerate(data['top_contributors'], 1):
            print(f"{Colors.BOLD}{i:2d}.{Colors.END} "
                  f"{Colors.GREEN}{contributor['name']}{Colors.END} "
                  f"<{contributor['email']}>")
            print(f"    {Colors.YELLOW}{contributor['commits']:,} commits{Colors.END}")
    
    @staticmethod
    def print_commit_frequency(data: Dict[str, Any]):
        """Print commit frequency analysis"""
        ReportGenerator.print_header(f"COMMIT FREQUENCY (Last {data['days_analyzed']} days)")
        
        print(f"Total Commits: {Colors.BOLD}{data['total_commits']:,}{Colors.END}")
        print(f"Average per Day: {Colors.BOLD}{data['average_per_day']:.2f}{Colors.END}\n")
        
        ReportGenerator.print_subheader("Top Authors (Recent Period)")
        for author, count in list(data['commits_by_author'].items())[:10]:
            bar = '█' * min(int(count / 2), 50)
            print(f"{author:30s} {Colors.GREEN}{bar}{Colors.END} {count}")
        
        ReportGenerator.print_subheader("Activity by Hour of Day")
        hours_data = data['commits_by_hour']
        if hours_data:
            max_commits = max(hours_data.values())
            for hour in range(24):
                count = hours_data.get(hour, 0)
                bar_length = int((count / max_commits) * 40) if max_commits > 0 else 0
                bar = '█' * bar_length
                print(f"{hour:02d}:00  {Colors.BLUE}{bar}{Colors.END} {count}")
    
    @staticmethod
    def print_code_churn(data: Dict[str, Any]):
        """Print code churn analysis"""
        ReportGenerator.print_header(f"CODE CHURN (Last {data['commits_analyzed']} commits)")
        
        print(f"{Colors.GREEN}Total Additions:{Colors.END} {data['total_additions']:,} lines")
        print(f"{Colors.RED}Total Deletions:{Colors.END} {data['total_deletions']:,} lines")
        print(f"{Colors.BOLD}Net Change:{Colors.END} {data['net_change']:+,} lines\n")
        
        ReportGenerator.print_subheader("Churn by Author")
        for author, stats in list(data['churn_by_author'].items())[:10]:
            total = stats['additions'] + stats['deletions']
            print(f"{author:30s} "
                  f"{Colors.GREEN}+{stats['additions']:,}{Colors.END} / "
                  f"{Colors.RED}-{stats['deletions']:,}{Colors.END} "
                  f"(total: {total:,})")
    
    @staticmethod
    def print_file_hotspots(data: Dict[str, Any]):
        """Print file hotspot analysis"""
        days_text = f"Last {data['days_analyzed']} days" if data['days_analyzed'] else "All time"
        ReportGenerator.print_header(f"FILE HOTSPOTS ({days_text})")
        
        print(f"Total Files Changed: {Colors.BOLD}{data['total_files_changed']:,}{Colors.END}\n")
        
        for i, (filename, changes) in enumerate(data['hotspots'], 1):
            bar = '█' * min(int(changes / 2), 50)
            print(f"{i:2d}. {Colors.YELLOW}{bar}{Colors.END} {changes:4d} - {filename}")


def export_json(data: Dict[str, Any], output_file: str):
    """Export data to JSON file"""
    with open(output_file, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"\n{Colors.GREEN}✓{Colors.END} Report exported to {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="Git Insights - Advanced Repository Analytics Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Full analysis of current repository
  %(prog)s --full
  
  # Analyze specific repository
  %(prog)s --repo /path/to/repo --full
  
  # Contributors analysis only
  %(prog)s --contributors
  
  # Recent activity (last 30 days)
  %(prog)s --frequency --days 30
  
  # Export to JSON
  %(prog)s --full --export report.json
        """
    )
    
    parser.add_argument('--repo', '-r', default='.', help='Path to git repository (default: current directory)')
    parser.add_argument('--full', '-f', action='store_true', help='Run full analysis')
    parser.add_argument('--summary', '-s', action='store_true', help='Show repository summary')
    parser.add_argument('--contributors', '-c', action='store_true', help='Analyze contributors')
    parser.add_argument('--frequency', action='store_true', help='Analyze commit frequency')
    parser.add_argument('--churn', action='store_true', help='Analyze code churn')
    parser.add_argument('--hotspots', action='store_true', help='Analyze file hotspots')
    parser.add_argument('--days', '-d', type=int, default=30, help='Number of days for frequency analysis (default: 30)')
    parser.add_argument('--limit', '-l', type=int, default=100, help='Limit for commits in churn analysis (default: 100)')
    parser.add_argument('--export', '-e', help='Export results to JSON file')
    
    args = parser.parse_args()
    
    # If no specific analysis requested, show help
    if not any([args.full, args.summary, args.contributors, args.frequency, args.churn, args.hotspots]):
        parser.print_help()
        return 1
    
    try:
        # Initialize repository
        repo = GitRepository(args.repo)
        analytics = AnalyticsEngine(repo)
        
        export_data = {}
        
        # Run requested analyses
        if args.full or args.summary:
            summary = analytics.generate_summary()
            ReportGenerator.print_summary(summary)
            export_data['summary'] = summary
        
        if args.full or args.contributors:
            contributors = analytics.analyze_contributors()
            ReportGenerator.print_contributors(contributors)
            export_data['contributors'] = contributors
        
        if args.full or args.frequency:
            frequency = analytics.analyze_commit_frequency(days=args.days)
            ReportGenerator.print_commit_frequency(frequency)
            export_data['frequency'] = frequency
        
        if args.full or args.churn:
            churn = analytics.analyze_code_churn(limit=args.limit)
            ReportGenerator.print_code_churn(churn)
            export_data['churn'] = churn
        
        if args.full or args.hotspots:
            hotspots = analytics.analyze_file_hotspots(days=args.days)
            ReportGenerator.print_file_hotspots(hotspots)
            export_data['hotspots'] = hotspots
        
        # Export if requested
        if args.export:
            export_json(export_data, args.export)
        
        print()
        return 0
    
    except ValueError as e:
        print(f"{Colors.RED}Error:{Colors.END} {e}", file=sys.stderr)
        return 1
    except RuntimeError as e:
        print(f"{Colors.RED}Error:{Colors.END} {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Analysis interrupted{Colors.END}")
        return 130
    except Exception as e:
        print(f"{Colors.RED}Unexpected error:{Colors.END} {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
