GoCab TAXI BOOKING SYSTEM - TKINTER GUI

Run from this folder:
    python main.py

The original terminal version is preserved as cli_main.py:
    python cli_main.py

No third-party packages are required. Tkinter is included with most standard Python installations.

Demo administrator: admin / Admin123!
Demo driver: driver1 / Driver123!
Customers can register using the graphical login screen.

Data remains in data/*.txt. Make a backup before testing with important data.

\nNEW FEATURE — DRIVER ACCEPT / DECLINE
1. Admin assigns a booking to a driver.
2. Driver logs in and selects the booking with status Assigned.
3. Driver clicks Accept selected booking or Decline selected booking.
4. The response is saved in data/bookings.txt and remains after restart.
5. Admin can see Accepted or Declined in the booking status. A declined booking can be reassigned.
\n

DASHBOARD AND USABILITY IMPROVEMENTS
- Dashboard summary cards show total, pending, accepted and cancelled bookings.
- Booking statuses are colour-coded in the booking table.
- Admins can add, view, edit and remove driver accounts using Manage drivers.
- A driver with assigned or accepted bookings cannot be removed until those bookings are cancelled or declined.
- Login and customer registration password fields include Show/Hide controls.

Driver management is available after signing in as an administrator. The existing JSON-line data files and CLI version are retained.
