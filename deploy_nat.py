import yaml
from jinja2 import Environment, FileSystemLoader
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoTimeoutException, NetmikoAuthenticationException

def load_inventory(filepath="inventory.yaml"):
    with open(filepath, "r") as file:
        return yaml.safe_load(file)
from jinja2 import Environment, FileSystemLoader
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoTimeoutException, NetmikoAuthenticationException

def load_inventory(filepath="inventory.yaml"):
    with open(filepath, "r") as file:
        return yaml.safe_load(file)

def render_config(template_folder, template_file, data):
    env = Environment(loader=FileSystemLoader(template_folder), trim_blocks=True, lstrip_blocks=True)
    template = env.get_template(template_file)
    return template.render(data)

def deploy_configurations():
    inventory = load_inventory()
    routers = inventory.get("routers", [])

    username = "netops"
    password = "C1sco123!"

    print("=" * 60)
    print("Starting Mutiara Logistics NAT Deployment via Netmiko")
    print("=" * 60)

    for router in routers:
        hostname = router["hostname"]
        ip = router["ip"]
        device_type = router.get("device_type", "cisco_ios")

        print(f"\n[+] Processing configuration for {hostname} ({ip})...")

        # Render device-specific commands using Jinja2
        rendered_commands = render_config("templates", "nat_template.j2", router)
        config_list = [line.strip() for line in rendered_commands.splitlines() if line.strip()]

        print(f"[i] Generated {len(config_list)} configuration lines:")
        for cmd in config_list:
            print(f"    {cmd}")

        device_params = {
            "device_type": device_type,
            "host": ip,
            "username": username,
            "password": password,
            "secret": password,
            "timeout": 20,
        }

        try:
            print(f"[>] Connecting to {hostname} over SSH...")
            connection = ConnectHandler(**device_params)
            connection.enable()

            print(f"[>] Applying configuration to {hostname}...")
            output = connection.send_config_set(config_list)

            print(f"[>] Saving running-config to startup-config...")
            connection.save_config()

            connection.disconnect()
            print(f"[✓] Successfully deployed NAT on {hostname}!")

        except NetmikoAuthenticationException:
            print(f"[X] Authentication failure on {hostname}. Check username and password.")
        except NetmikoTimeoutException:
            print(f"[X] Connection timed out for {hostname} at {ip}. Check network path.")
        except Exception as error:
            print(f"[X] Error encountered on {hostname}: {error}")

    print("\n" + "=" * 60)
    print("Automation Deployment Completed")
    print("=" * 60)

if __name__ == "__main__":
    deploy_configurations()
