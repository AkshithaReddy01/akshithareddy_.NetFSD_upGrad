# Smart IT Service Desk & System Monitoring Automation

A comprehensive Python-based IT Service Desk automation system for TechNova Solutions, implementing ITIL best practices, SLA management, and system monitoring.

## Features

### Core Functionality
- **Ticket Management**: Create, view, update, search, and delete support tickets
- **Priority Assignment**: Automatic priority assignment based on issue type
- **SLA Management**: SLA tracking with breach detection and escalation alerts
- **System Monitoring**: Real-time CPU, RAM, and disk usage monitoring
- **Problem Management**: Automatic problem record creation for recurring issues
- **Reporting**: Daily and monthly reports with comprehensive analytics

### ITIL Implementation
- **Incident Management**: Handle unexpected service disruptions
- **Service Request Management**: Process user requests for services
- **Problem Management**: Track and resolve root causes of recurring issues
- **Change Request Tracking**: Monitor system changes and improvements

### Advanced Features
- **Automated Alerting**: System threshold monitoring with ticket creation
- **Performance Analytics**: Track resolution times and SLA compliance
- **Data Persistence**: JSON-based storage with CSV backups
- **Comprehensive Logging**: Detailed event tracking for audit purposes
- **Exception Handling**: Robust error management and user feedback

## Installation

### Prerequisites
- Python 3.7 or higher
- Required packages: `psutil`

### Setup
1. Clone or download the project
2. Install required packages:
```bash
pip install psutil
```

3. Navigate to the project directory:
```bash
cd smart_it_service_desk
```

4. Run the application:
```bash
python -m src.main
```

## Screenshots

### Main Application Interface
![Main Menu](screenshots/main_menu.png)

### Ticket Creation
![Ticket Creation](screenshots/ticket_creation.png)

### View All Tickets
![View Tickets](screenshots/view_tickets.png)

### System Monitoring
![System Monitoring](screenshots/system_monitoring.png)

### Daily Report
![Daily Report](screenshots/daily_report.png)

### Advanced Python Features
![Advanced Features](screenshots/Advance_features.png)

### Test Results
![Test Results](screenshots/test_results.png)

### Data Files
![Tickets JSON](screenshots/Tickets_json.png)
![Problem Records JSON](screenshots/Problem_json.png)
![Configuration JSON](screenshots/config_json.png)

### Logs Output
![Sample Logs](screenshots/Sample_logs.png)
![Log Output](screenshots/log_output.png)

## Project Structure

```
project/
│
├── src/                # Your Python code
│   ├── main.py         # Main application entry point
│   ├── tickets.py      # Ticket management classes
│   ├── monitor.py      # System monitoring
│   ├── reports.py      # Report generation
│   ├── itil.py         # ITIL workflows
│   ├── logger.py       # Advanced logging system
│   ├── utils.py        # Utilities
│   ├── advanced_features.py # Advanced Python concepts
│   ├── test_suite.py   # Comprehensive test suite
│   └── demo.py         # Demo script
│
├── data/               # Sample JSON/CSV files
│   ├── tickets.json    # Ticket data storage
│   ├── problems.json   # Problem records storage
│   ├── change_requests.json # Change requests storage
│   ├── backup.csv      # CSV backup of tickets
│   ├── config.json     # Configuration settings
│   └── sample_*.json   # Sample data files for GitHub submission
│
├── logs/               # Log output (.log files)
│   └── app.log         # Application logs
│
├── screenshots/        # All screenshots
│   ├── main_menu.png   # Main application interface
│   ├── ticket_creation.png # Ticket creation
│   ├── view_tickets.png # Ticket list view
│   ├── system_monitoring.png # System monitoring
│   ├── daily_report.png # Daily report
│   ├── Advance_features.png # Advanced features demo
│   ├── test_results.png # Test suite results
│   ├── Problem_json.png # Problem records JSON
│   ├── Sample_logs.png # Sample logs output
│   ├── Tickets_json.png # Tickets JSON file
│   ├── config_json.png # Configuration JSON
│   └── log_output.png # Log output examples
│
├── README.md           # This documentation
└── requirements.txt    # Python dependencies
```

## Usage

### Main Menu Options

1. **Create Ticket**: Raise a new support ticket
2. **View All Tickets**: Display all existing tickets
3. **Search Ticket by ID**: Find specific tickets
4. **Update Ticket Status**: Change ticket status (Open/In Progress/Closed)
5. **Close Ticket**: Mark ticket as resolved
6. **Delete Ticket**: Remove ticket from system
7. **System Monitoring**: Check system health metrics
8. **Generate Daily Report**: View today's service desk statistics
9. **Generate Monthly Report**: View monthly trends and analytics
10. **View Problem Records**: Check problem management records
11. **Exit**: Close the application

### Priority Assignment

The system automatically assigns priorities based on issue type:

| Issue Type | Priority | SLA Time |
|------------|----------|----------|
| Server Down | P1 | 1 Hour |
| Internet Down | P2 | 4 Hours |
| Laptop Slow | P3 | 8 Hours |
| Password Reset | P4 | 24 Hours |

### System Monitoring Thresholds

- **CPU Usage**: Alert when > 90%
- **Memory Usage**: Alert when > 95%
- **Disk Free Space**: Alert when < 10%

### SLA Management

- **P1**: Escalation after 30 minutes, SLA breach after 1 hour
- **P2**: Escalation after 2 hours, SLA breach after 4 hours
- **P3**: Escalation after 6 hours, SLA breach after 8 hours
- **P4**: Escalation after 18 hours, SLA breach after 24 hours

## Classes and Architecture

### Core Classes

#### Ticket (Base Class)
- Encapsulates basic ticket properties
- Auto-generates unique ticket IDs
- Handles priority assignment and SLA calculation

#### IncidentTicket (Inherits from Ticket)
- Manages service disruption incidents
- Includes impact and urgency assessment
- Classifies incident types

#### ServiceRequest (Inherits from Ticket)
- Handles user service requests
- Includes approval workflow
- Tracks request types

#### ProblemRecord
- Manages problem records for recurring issues
- Tracks root cause analysis
- Links related incidents

#### SystemMonitor
- Monitors CPU, RAM, and disk usage
- Creates alert tickets for threshold breaches
- Provides performance analytics

#### ReportGenerator
- Generates daily and monthly reports
- Provides SLA compliance analytics
- Exports data to various formats

### Utility Classes

#### Logger
- Comprehensive event logging
- Error tracking and debugging support
- Audit trail maintenance

#### FileManager
- Handles data persistence
- Manages JSON and CSV operations
- Creates automated backups

#### ConfigManager
- Manages application configuration
- Handles system thresholds and SLA settings
- Provides runtime configuration access

## Exception Handling

The system implements comprehensive exception handling for:

- **File Operations**: File not found, permission errors, corruption
- **Input Validation**: Empty fields, invalid formats, wrong ticket IDs
- **System Operations**: Monitoring failures, resource access issues
- **Data Integrity**: JSON parsing errors, data validation failures

## Debugging Features

The system includes debugging utilities:

- **Variable Tracing**: Print variable values and types
- **Function Call Tracing**: Track function execution
- **Error Context Logging**: Detailed error information with context
- **Breakpoint Support**: Manual debugging checkpoints

## Reports

### Daily Report Includes:
- Total tickets raised today
- Open/closed ticket counts
- Priority distribution
- Department breakdown
- Category statistics
- Average resolution time
- SLA compliance rate

### Monthly Report Includes:
- Monthly ticket trends
- Most common issues
- Department analysis
- Weekly breakdowns
- SLA performance metrics
- Problem records summary
- Performance recommendations

## Configuration

System configuration is stored in `data/config.json` and includes:

- SLA timeframes by priority
- Escalation thresholds
- System monitoring thresholds
- Problem creation thresholds
- Backup intervals
- Log retention settings

## Data Storage

- **Tickets**: Stored in `data/tickets.json`
- **Problem Records**: Stored in `data/problems.json`
- **Backups**: CSV format in `data/backup.csv`
- **Logs**: Text format in `logs/app.log`
- **Configuration**: JSON format in `data/config.json`

## Logs Output

The application maintains comprehensive logs in `logs/app.log` that include:

- **Application Events**: Start/stop, user actions, errors
- **Ticket Operations**: Creation, updates, closures, deletions
- **System Monitoring**: Health checks, threshold alerts, performance data
- **SLA Management**: Breach alerts, escalation notifications
- **ITIL Workflows**: Problem records, change requests, approvals
- **Error Handling**: Detailed error messages and debugging information

Sample log entries:
```
[2026-04-30 08:15:00] INFO: Ticket TICKET-A1B2: Created - Alice Johnson - Server issue
[2026-04-30 09:30:00] INFO: Ticket TICKET-C3D4: Closed - Password reset completed
[2026-04-30 11:30:00] WARNING: SLA: TICKET-A1B2 - ESCALATION NEEDED - P1 ticket unresolved
[2026-04-30 15:00:00] INFO: System health check completed - CPU: 29.9%, Memory: 88.3%, Disk: 71.6% free
```

## Security Considerations

- All data is stored locally (no external API dependencies)
- Input validation prevents injection attacks
- Error messages don't expose sensitive system information
- Logs are sanitized for security-sensitive information

## Performance Optimization

- Efficient JSON serialization/deserialization
- Lazy loading of ticket data
- Optimized database queries
- Memory-efficient monitoring
- Background processing for reports

## Future Enhancements

Potential improvements for future versions:

1. **Web Interface**: Browser-based management console
2. **Email Notifications**: Automated email alerts for SLA breaches
3. **API Integration**: RESTful API for external integrations
4. **Multi-tenant Support**: Support for multiple organizations
5. **Advanced Analytics**: Machine learning for trend prediction
6. **Mobile App**: Native mobile application for ticket management
7. **Integration Platforms**: Connect with popular ITSM tools

## Troubleshooting

### Common Issues

1. **Permission Errors**: Ensure write access to data directory
2. **Missing Dependencies**: Install required packages with pip
3. **Data Corruption**: Check JSON file integrity
4. **Memory Issues**: Monitor system resources during operation

### Log Analysis

Check `data/logs.txt` for detailed error information and system events.

## Support

For technical support or questions about the system:
1. Check the logs for error details
2. Verify system requirements are met
3. Ensure proper file permissions
4. Review configuration settings



---

