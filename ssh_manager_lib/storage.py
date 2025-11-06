#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Server Storage Management
Handles loading/saving server configurations to JSON
"""

import json
import os

from terminatorlib.util import err


class ServerStorage:
    """Manages server configuration storage"""

    def __init__(self):
        self.config_file = os.path.join(
            os.path.expanduser("~"), ".config", "terminator", "ssh_servers.json"
        )
        self.servers = self.load_servers()

    def load_servers(self):
        """
        Load servers from JSON file

        Returns:
            list: List of server dictionaries
        """
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                err(f"Failed to load SSH servers: {e}")
                return []
        return []

    def save_servers(self):
        """Save servers to JSON file"""
        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(self.servers, f, indent=2, ensure_ascii=False)
        except Exception as e:
            err(f"Failed to save SSH servers: {e}")

    def add_server(self, server):
        """
        Add a new server

        Args:
            server (dict): Server configuration
        """
        self.servers.append(server)
        self.save_servers()

    def update_server(self, old_server, new_server):
        """
        Update an existing server

        Args:
            old_server (dict): Old server configuration
            new_server (dict): New server configuration
        """
        try:
            index = self.servers.index(old_server)
            self.servers[index] = new_server
            self.save_servers()
        except ValueError:
            err("Server not found in list")

    def delete_server(self, server):
        """
        Delete a server

        Args:
            server (dict): Server to delete
        """
        try:
            self.servers.remove(server)
            self.save_servers()
        except ValueError:
            err("Server not found in list")

    def search_servers(self, query):
        """
        Search servers by name or host

        Args:
            query (str): Search query

        Returns:
            list: Filtered list of servers
        """
        if not query:
            return self.servers

        query_lower = query.lower()
        return [
            server
            for server in self.servers
            if query_lower in server.get("name", "").lower()
            or query_lower in server.get("host", "").lower()
        ]
