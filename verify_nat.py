import yaml
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoTimeoutException, NetmikoAuthenticationException

def load_inventory(filepath="inventory.yaml"):
    with open(filepath, "r") as file:
        return yaml.safe_load(file)

def verify_nat():
    inventory = load_inventory()
    routers = inventory.get("routers", inventory)

    print("=" * 60)
    print("Starting Automated NAT Verification for Mutiara Logistics")
    print("=" * 60)

    summary = []

    for router in routers:
        hostname = router.get("name", router.get("hostname", "Unknown"))
        ip = router.get("ip", router.get("host"))
        username = router.get("username", "netops")
        password = router.get("password", "C1sco123!")

        print(f"\n[+] Connecting to {hostname} ({ip})...")

        device_params = {
            "device_type": "cisco_ios",
            "host": ip,
            "username": username,
            "password": password,
            "secret": password,
            "timeout": 15,
        }

        try:
            net_connect = ConnectHandler(**device_params)
            net_connect.enable()

            trans_output = net_connect.send_command("show ip nat translations")
            stats_output = net_connect.send_command("show ip nat statistics")
            net_connect.disconnect()

            print(f"--- {hostname} NAT Translations ---")
            print(trans_output if trans_output.strip() else "No active dynamic translations.")

            has_translations = bool(trans_output.strip())
            has_stats = "Total active translations" in stats_output

            if has_translations or has_stats:
                status = "PASS"
                details = "NAT rules active and translating"
            else:
                status = "WARN"
                details = "No translations found"

            summary.append((hostname, ip, status, details))

        except NetmikoTimeoutException:
            print(f"[X] Connection timed out for {hostname} at {ip}.")
            summary.append((hostname, ip, "FAIL", "SSH Timeout"))
        except NetmikoAuthenticationException:
            print(f"[X] Authentication failed for {hostname}.")
            summary.append((hostname, ip, "FAIL", "Auth Failure"))
        except Exception as e:
            print(f"[X] Error on {hostname}: {str(e)}")
            summary.append((hostname, ip, "FAIL", str(e)))

    print("\n" + "=" * 60)
    print("NAT AUTOMATION VERIFICATION SUMMARY")
    print("=" * 60)
    print(f"{'Router':<10} {'Management IP':<16} {'Status':<8} {'Details'}")
    print("-" * 60)
    for host, ip, stat, detail in summary:
        print(f"{host:<10} {ip:<16} {stat:<8} {detail}")
    print("=" * 60)

if __name__ == "__main__":
    verify_nat()
