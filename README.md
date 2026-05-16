# Bongo Cat Xbox Guitar Stream Overlay

An interactive, animated Bongo Cat overlay for live streams or local fun that mirrors your Xbox 360/One Guitar Hero controller inputs. 

Thanks to background hardware threading, this overlay **continues tracking and rendering your fret and strum inputs even when it is minimized or out of focus** (e.g., while you are actively playing *Clone Hero* or *Guitar Hero* in another window).

---

## 📋 System Requirements

To run this application, you must have the following installed on your machine:

* **Python:** Version `3.12` or higher.
* **Operating System:** Windows (highly recommended for the native hardware input listener), macOS, or Linux.
* **Hardware:** An XInput-compatible guitar controller (Xbox 360, Xbox One, or a guitar mapped to XInput protocols via tools like Santroller).

---

## 🚀 Installation & Setup via PowerShell

Follow these steps to get your Bongo Cat up and running using Windows PowerShell:

### Step 1: Open PowerShell in your Project Directory
Navigate to your project folder where `main.py` is located, hold `Shift`, right-click in an empty space, and select **Open PowerShell window here**.

### Step 2: Set Up a Virtual Environment (Optional but Recommended)
Run the following command to create an isolated environment:
```powershell
python -m venv venv