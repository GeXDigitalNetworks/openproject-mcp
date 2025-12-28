"""OpenProject API Client"""

import os
import json
import logging
import base64
import ssl
from typing import Dict, List, Optional, Any
from urllib.parse import quote
import aiohttp

from core.config import Config
from core.utils import parse_duration_to_hours, hours_to_duration, extract_budget

logger = logging.getLogger(__name__)

# Version information
__version__ = "1.2.0"

# Default page size for API requests
DEFAULT_PAGE_SIZE = 50000


class OpenProjectClient:
    """Client for the OpenProject API v3 with optional proxy support"""

    def __init__(self, base_url: str, api_key: str, proxy: Optional[str] = None, verify_ssl: bool = True):
        """
        Initialize the OpenProject client.

        Args:
            base_url: The base URL of the OpenProject instance
            api_key: API key for authentication
            proxy: Optional HTTP proxy URL
            verify_ssl: Whether to verify SSL certificates
        """
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.proxy = proxy
        self.verify_ssl = verify_ssl

        # Setup headers with Basic Auth
        self.headers = {
            "Authorization": f"Basic {self._encode_api_key()}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": f"OpenProject-MCP/{__version__}",
        }

        logger.info(f"OpenProject Client initialized for: {self.base_url}")
        if self.proxy:
            logger.info(f"Using proxy: {self.proxy}")

    def _encode_api_key(self) -> str:
        """Encode API key for Basic Auth"""
        credentials = f"apikey:{self.api_key}"
        return base64.b64encode(credentials.encode()).decode()

    async def _request(
        self, method: str, endpoint: str, data: Optional[Dict] = None
    ) -> Dict:
        """
        Execute an API request.

        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            data: Optional request body data

        Returns:
            Dict: Response data from the API

        Raises:
            Exception: If the request fails
        """
        url = f"{self.base_url}/api/v3{endpoint}"

        logger.debug(f"API Request: {method} {url}")
        if data:
            logger.debug(f"Request body: {json.dumps(data, indent=2)}")

        # Configure SSL
        if self.verify_ssl:
            ssl_context = ssl.create_default_context()
        else:
            logger.warning("SSL certificate verification is DISABLED. This is insecure for production use.")
            ssl_context = ssl.create_default_context()
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE

        connector = aiohttp.TCPConnector(ssl=ssl_context)
        timeout = aiohttp.ClientTimeout(total=30)

        async with aiohttp.ClientSession(
            connector=connector, timeout=timeout
        ) as session:
            try:
                # Build request parameters
                request_params = {
                    "method": method,
                    "url": url,
                    "headers": self.headers,
                    "json": data,
                }

                # Add proxy if configured
                if self.proxy:
                    request_params["proxy"] = self.proxy

                async with session.request(**request_params) as response:
                    response_text = await response.text()

                    logger.debug(f"Response status: {response.status}")

                    # Parse response
                    try:
                        response_json = (
                            json.loads(response_text) if response_text else {}
                        )
                    except json.JSONDecodeError:
                        logger.error(f"Invalid JSON response: {response_text[:200]}...")
                        response_json = {}

                    # Handle errors
                    if response.status >= 400:
                        error_msg = self._format_error_message(
                            response.status, response_text
                        )
                        raise Exception(error_msg)

                    return response_json

            except aiohttp.ClientError as e:
                logger.error(f"Network error: {str(e)}")
                raise Exception(f"Network error accessing {url}: {str(e)}")

    def _format_error_message(self, status: int, response_text: str) -> str:
        """Format error message based on HTTP status code"""
        base_msg = f"API Error {status}: {response_text}"

        error_hints = {
            401: "Authentication failed. Please check your API key.",
            403: "Access denied. The user lacks required permissions.",
            404: "Resource not found. Please verify the URL and resource exists.",
            407: "Proxy authentication required.",
            500: "Internal server error. Please try again later.",
            502: "Bad gateway. The server or proxy is not responding correctly.",
            503: "Service unavailable. The server might be under maintenance.",
        }

        if status in error_hints:
            base_msg += f"\n\n{error_hints[status]}"

        return base_msg

    async def test_connection(self) -> Dict:
        """Test the API connection and authentication"""
        logger.info("Testing API connection...")
        return await self._request("GET", "")

    async def check_permissions(self) -> Dict:
        """
        Check user permissions and capabilities.

        Returns:
            Dict: User information including permissions
        """
        try:
            return await self._request("GET", "/users/me")
        except Exception as e:
            logger.error(f"Failed to check permissions: {e}")
            return {}

    async def get_types(self, project_id: Optional[int] = None) -> Dict:
        """
        Retrieve available work package types.

        Args:
            project_id: Optional project ID to filter types by

        Returns:
            Dict: API response containing types
        """
        if project_id:
            endpoint = f"/projects/{project_id}/types?pageSize={DEFAULT_PAGE_SIZE}"
        else:
            endpoint = f"/types?pageSize={DEFAULT_PAGE_SIZE}"

        result = await self._request("GET", endpoint)

        # Ensure proper response structure
        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []

        return result

    async def get_statuses(self) -> Dict:
        """
        Retrieve available work package statuses.

        Returns:
            Dict: API response containing statuses
        """
        result = await self._request("GET", f"/statuses?pageSize={DEFAULT_PAGE_SIZE}")

        # Ensure proper response structure
        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []

        return result

    async def get_priorities(self) -> Dict:
        """
        Retrieve available work package priorities.

        Returns:
            Dict: API response containing priorities
        """
        result = await self._request("GET", f"/priorities?pageSize={DEFAULT_PAGE_SIZE}")

        # Ensure proper response structure
        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []

        return result

    async def create_comment(self, work_package_id: int, comment: str) -> Dict:
        """
        Create a comment on a work package.

        Args:
            work_package_id: The work package ID
            comment: The comment text

        Returns:
            Dict: Created comment data
        """
        payload = {
            "comment": {
                "raw": comment
            }
        }
        return await self._request("POST", f"/work_packages/{work_package_id}/activities", payload)

    async def get_comment(self, work_package_id: int) -> Dict:
        """
        Get comments for a work package.

        Args:
            work_package_id: The work package ID

        Returns:
            Dict: Comments data
        """
        result = await self._request("GET", f"/work_packages/{work_package_id}/activities?pageSize={DEFAULT_PAGE_SIZE}")
        
        # Ensure proper response structure
        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []
        
        return result

    async def update_comment(self, comment_id: int, comment: str) -> Dict:
        """
        Update a comment (Issue #7 fix preserved).

        Args:
            comment_id: The comment ID (activity ID)
            comment: The new comment text

        Returns:
            Dict: Updated comment data
        """
        # Get current activity to retrieve lock version
        current_activity = await self._request("GET", f"/activities/{comment_id}")
        
        # Direct string payload (not nested "raw" wrapper) - Issue #7 fix
        payload = {
            "comment": comment,
            "lockVersion": current_activity.get("lockVersion", 0)
        }
        return await self._request("PATCH", f"/activities/{comment_id}", payload)

    async def get_budgets(self, project_id: Optional[int] = None) -> Dict:
        """
        Retrieve budgets (cost objects).
        
        Args:
            project_id: Optional project ID to filter budgets by project
        
        Returns:
            Dict: API response containing budgets
        """
        if project_id:
            endpoint = f"/projects/{project_id}/budgets"
        else:
            endpoint = "/budgets"
        
        # Add page size parameter
        endpoint = f"{endpoint}?pageSize={DEFAULT_PAGE_SIZE}"
        
        result = await self._request("GET", endpoint)
        
        # Ensure proper response structure
        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []
        
        return result

    async def get_projects(self, filters: Optional[str] = None, active_only: bool = True) -> Dict:
        """
        Retrieve all projects.

        Args:
            filters: Optional JSON-encoded filter string
            active_only: Show only active projects (default: True)

        Returns:
            Dict: API response containing projects
        """
        from urllib.parse import quote
        
        endpoint = "/projects"
        query_params = []
        
        if filters:
            encoded_filters = quote(filters)
            query_params.append(f"filters={encoded_filters}")
        
        query_params.append(f"pageSize={DEFAULT_PAGE_SIZE}")
        
        if query_params:
            endpoint += "?" + "&".join(query_params)

        result = await self._request("GET", endpoint)

        # Ensure proper response structure
        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []

        return result

    async def get_project(self, project_id: int) -> Dict:
        """
        Retrieve a specific project by ID, including parent and ancestors info.
        
        Issue #3 fix: Includes parent and ancestors hierarchy.

        Args:
            project_id: The project ID

        Returns:
            Dict: Project data with parent and ancestors
        """
        result = await self._request("GET", f"/projects/{project_id}")

        # Add parent information from _links.parent
        parent_obj = None
        if "_links" in result and "parent" in result["_links"]:
            parent_link = result["_links"]["parent"]
            if parent_link and parent_link.get("href"):
                parent_obj = {
                    "id": int(parent_link["href"].rstrip('/').split("/")[-1]),
                    "name": parent_link.get("title")
                }
        result["parent"] = parent_obj

        # Add ancestors information from _links.ancestors
        ancestors_list = []
        if "_links" in result and "ancestors" in result["_links"]:
            ancestors_links = result["_links"]["ancestors"]
            if isinstance(ancestors_links, list):
                for ancestor_link in ancestors_links:
                    if ancestor_link and ancestor_link.get("href"):
                        ancestor_id = int(ancestor_link["href"].rstrip('/').split("/")[-1])
                        ancestor_name = ancestor_link.get("title")
                        ancestors_list.append({"id": ancestor_id, "name": ancestor_name})
        result["ancestors"] = ancestors_list

        return result

    async def get_subprojects_of(self, parent_project_id: int) -> Dict:
        """
        Retrieve all direct subprojects of a parent project.
        
        Issue #4 fix: Uses parent filter to discover subprojects.
        
        Args:
            parent_project_id: The parent project ID
        
        Returns:
            Dict: API response containing subprojects in _embedded.elements
        """
        import json
        from urllib.parse import quote
        
        filter_json = json.dumps([{"parent": {"operator": "=", "values": [str(parent_project_id)]}}])
        filter_encoded = quote(filter_json)
        
        result = await self._request(
            "GET", 
            f"/projects?filters={filter_encoded}&pageSize={DEFAULT_PAGE_SIZE}"
        )
        
        # Ensure proper response structure
        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []
        
        return result

    async def create_project(self, data: Dict) -> Dict:
        """
        Create a new project.

        Args:
            data: Project data including name, identifier, description, etc.

        Returns:
            Dict: Created project data
        """
        payload = {}

        # Set required fields
        if "name" in data:
            payload["name"] = data["name"]
        if "identifier" in data:
            payload["identifier"] = data["identifier"]
        if "description" in data:
            payload["description"] = {"raw": data["description"]}
        if "public" in data:
            payload["public"] = data["public"]
        if "status" in data:
            payload["status"] = data["status"]
        if "parent_id" in data:
            if "_links" not in payload:
                payload["_links"] = {}
            payload["_links"]["parent"] = {
                "href": f"/api/v3/projects/{data['parent_id']}"
            }

        return await self._request("POST", "/projects", payload)

    async def update_project(self, project_id: int, data: Dict) -> Dict:
        """
        Update an existing project.

        Args:
            project_id: The project ID
            data: Update data including fields to modify

        Returns:
            Dict: Updated project data
        """
        # First get current project to get lock version
        try:
            current_project = await self.get_project(project_id)
            lock_version = current_project.get("lockVersion", 0)
        except:
            lock_version = 0

        # Prepare payload with lock version
        payload = {"lockVersion": lock_version}

        # Add fields to update
        if "name" in data:
            payload["name"] = data["name"]
        if "identifier" in data:
            payload["identifier"] = data["identifier"]
        if "description" in data:
            payload["description"] = {"raw": data["description"]}
        if "public" in data:
            payload["public"] = data["public"]
        if "status" in data:
            payload["status"] = data["status"]
        if "parent_id" in data:
            if "_links" not in payload:
                payload["_links"] = {}
            payload["_links"]["parent"] = {
                "href": f"/api/v3/projects/{data['parent_id']}"
            }

        return await self._request("PATCH", f"/projects/{project_id}", payload)

    async def delete_project(self, project_id: int) -> bool:
        """
        Delete a project.

        Args:
            project_id: The project ID

        Returns:
            bool: True if successful
        """
        await self._request("DELETE", f"/projects/{project_id}")
        return True

    async def get_work_packages(
        self,
        project_id: Optional[int] = None,
        filters: Optional[str] = None,
        offset: Optional[int] = None,
        page_size: Optional[int] = DEFAULT_PAGE_SIZE,
    ) -> Dict:
        """
        Retrieve work packages.

        Args:
            project_id: Optional project ID to filter by
            filters: Optional JSON-encoded filter string
            offset: Optional starting index for pagination
            page_size: Optional number of results per page

        Returns:
            Dict: API response containing work packages
        """
        if project_id:
            endpoint = f"/projects/{project_id}/work_packages"
        else:
            endpoint = "/work_packages"

        query_params = []
        if filters:
            encoded_filters = quote(filters)
            query_params.append(f"filters={encoded_filters}")
        if offset is not None:
            query_params.append(f"offset={offset}")
        if page_size is not None:
            query_params.append(f"pageSize={page_size}")

        if query_params:
            endpoint += "?" + "&".join(query_params)

        result = await self._request("GET", endpoint)

        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []

        return result

    async def get_work_package(self, work_package_id: int) -> Dict:
        """
        Retrieve a specific work package by ID.

        Args:
            work_package_id: The work package ID

        Returns:
            Dict: Work package data with estimated_time in hours and budget info
        """
        result = await self._request("GET", f"/work_packages/{work_package_id}")
        
        # Convert estimatedTime to hours
        estimated_time_raw = result.get('estimatedTime')
        result['estimated_time'] = parse_duration_to_hours(estimated_time_raw)
        
        # Extract budget information
        budget_info = extract_budget(result)
        result['budget'] = budget_info.get('name')
        result['budget_id'] = budget_info.get('id')
        
        return result

    async def create_work_package(self, data: Dict) -> Dict:
        """
        Create a new work package.
        
        Issue #5 fix: Handles estimated_time field with duration conversion.
        Issue #6 fix: Handles budget field with form validation.

        Args:
            data: Work package data including project, subject, type, etc.

        Returns:
            Dict: Created work package data
        """
        # Prepare initial payload for form
        form_payload = {"_links": {}}

        if "project_id" in data:
            form_payload["_links"]["project"] = {
                "href": f"/api/v3/projects/{data['project_id']}"
            }
        if "type_id" in data:
            form_payload["_links"]["type"] = {"href": f"/api/v3/types/{data['type_id']}"}

        if "subject" in data:
            form_payload["subject"] = data["subject"]

        # Get form with initial payload
        form = await self._request("POST", "/work_packages/form", form_payload)

        # Use form payload and add additional fields
        payload = form.get("payload", form_payload)
        payload["lockVersion"] = form.get("lockVersion", 0)

        if "description" in data:
            payload["description"] = {"raw": data["description"]}
        if "priority_id" in data:
            if "_links" not in payload:
                payload["_links"] = {}
            payload["_links"]["priority"] = {
                "href": f"/api/v3/priorities/{data['priority_id']}"
            }
        if "assignee_id" in data:
            if "_links" not in payload:
                payload["_links"] = {}
            payload["_links"]["assignee"] = {
                "href": f"/api/v3/users/{data['assignee_id']}"
            }

        # Add date fields (ISO 8601 format: YYYY-MM-DD)
        if "start_date" in data:
            payload["startDate"] = data["start_date"]
        if "due_date" in data:
            payload["dueDate"] = data["due_date"]
        if "date" in data:
            payload["date"] = data["date"]
        
        # Add budget_id if provided (Issue #6 fix)
        if "budget_id" in data and data["budget_id"]:
            if "_links" not in payload:
                payload["_links"] = {}
            payload["_links"]["budget"] = {
                "href": f"/api/v3/budgets/{data['budget_id']}"
            }
        
        # Add estimated_time if provided (Issue #5 fix)
        if "estimated_time" in data:
            duration_str = hours_to_duration(data["estimated_time"])
            if duration_str:
                payload["estimatedTime"] = duration_str

        result = await self._request("POST", "/work_packages", payload)
        
        # Convert estimated_time in response
        estimated_time_raw = result.get('estimatedTime')
        result['estimated_time'] = parse_duration_to_hours(estimated_time_raw)
        
        # Extract budget information
        budget_info = extract_budget(result)
        result['budget'] = budget_info.get('name')
        result['budget_id'] = budget_info.get('id')
        
        return result

    async def update_work_package(self, work_package_id: int, data: Dict) -> Dict:
        """
        Update an existing work package using form-based validation.
        
        Issue #5 fix: Handles estimated_time field with duration conversion.
        Issue #6 fix: Handles budget field with form validation.

        Args:
            work_package_id: The work package ID
            data: Update data including fields to modify

        Returns:
            Dict: Updated work package data
        """
        # First get current work package to get lock version
        current_wp = await self.get_work_package(work_package_id)

        form_payload = {"lockVersion": current_wp.get("lockVersion", 0)}

        if "subject" in data:
            form_payload["subject"] = data["subject"]
        if "description" in data:
            form_payload["description"] = {"raw": data["description"]}
        if "type_id" in data:
            if "_links" not in form_payload:
                form_payload["_links"] = {}
            form_payload["_links"]["type"] = {"href": f"/api/v3/types/{data['type_id']}"}
        if "status_id" in data:
            if "_links" not in form_payload:
                form_payload["_links"] = {}
            form_payload["_links"]["status"] = {
                "href": f"/api/v3/statuses/{data['status_id']}"
            }
        if "priority_id" in data:
            if "_links" not in form_payload:
                form_payload["_links"] = {}
            form_payload["_links"]["priority"] = {
                "href": f"/api/v3/priorities/{data['priority_id']}"
            }
        if "assignee_id" in data:
            if "_links" not in form_payload:
                form_payload["_links"] = {}
            form_payload["_links"]["assignee"] = {
                "href": f"/api/v3/users/{data['assignee_id']}"
            }
        if "percentage_done" in data:
            form_payload["percentageDone"] = data["percentage_done"]

        # Add date fields
        if "start_date" in data:
            form_payload["startDate"] = data["start_date"]
        if "due_date" in data:
            form_payload["dueDate"] = data["due_date"]
        if "date" in data:
            form_payload["date"] = data["date"]
        
        # Add budget_id if provided (Issue #6 fix)
        if "budget_id" in data:
            if "_links" not in form_payload:
                form_payload["_links"] = {}
            if data["budget_id"] is None:
                form_payload["_links"]["budget"] = {"href": None}
            else:
                form_payload["_links"]["budget"] = {
                    "href": f"/api/v3/budgets/{data['budget_id']}"
                }
        
        # Add estimated_time if provided (Issue #5 fix)
        if "estimated_time" in data:
            duration_str = hours_to_duration(data["estimated_time"])
            if duration_str:
                form_payload["estimatedTime"] = duration_str

        # Validate using form endpoint
        form = await self._request(
            "POST", f"/work_packages/{work_package_id}/form", form_payload
        )

        payload = form.get("payload", form_payload)
        payload["lockVersion"] = form.get("lockVersion", current_wp.get("lockVersion", 0))

        result = await self._request(
            "PATCH", f"/work_packages/{work_package_id}", payload
        )
        
        # Convert estimated_time in response
        estimated_time_raw = result.get('estimatedTime')
        result['estimated_time'] = parse_duration_to_hours(estimated_time_raw)
        
        # Extract budget information
        budget_info = extract_budget(result)
        result['budget'] = budget_info.get('name')
        result['budget_id'] = budget_info.get('id')
        
        return result

    async def delete_work_package(self, work_package_id: int) -> bool:
        """
        Delete a work package.

        Args:
            work_package_id: The work package ID

        Returns:
            bool: True if successful
        """
        await self._request("DELETE", f"/work_packages/{work_package_id}")
        return True

    async def set_work_package_parent(
        self, work_package_id: int, parent_id: int
    ) -> Dict:
        """
        Set a parent for a work package (create parent-child relationship).

        Args:
            work_package_id: The work package ID to become a child
            parent_id: The work package ID to become the parent

        Returns:
            Dict: Updated work package data
        """
        try:
            current_wp = await self.get_work_package(work_package_id)
            lock_version = current_wp.get("lockVersion", 0)
        except:
            lock_version = 0

        payload = {
            "lockVersion": lock_version,
            "_links": {"parent": {"href": f"/api/v3/work_packages/{parent_id}"}},
        }

        return await self._request(
            "PATCH", f"/work_packages/{work_package_id}", payload
        )

    async def remove_work_package_parent(self, work_package_id: int) -> Dict:
        """
        Remove parent relationship from a work package (make it top-level).

        Args:
            work_package_id: The work package ID to remove parent from

        Returns:
            Dict: Updated work package data
        """
        try:
            current_wp = await self.get_work_package(work_package_id)
            lock_version = current_wp.get("lockVersion", 0)
        except:
            lock_version = 0

        payload = {"lockVersion": lock_version, "_links": {"parent": {"href": None}}}

        return await self._request(
            "PATCH", f"/work_packages/{work_package_id}", payload
        )

    async def list_work_package_children(
        self, parent_id: int, include_descendants: bool = False
    ) -> Dict:
        """
        List all child work packages of a parent.

        Args:
            parent_id: The parent work package ID
            include_descendants: If True, includes grandchildren and below

        Returns:
            Dict: API response containing child work packages
        """
        filters = json.dumps(
            [{"parent": {"operator": "=", "values": [str(parent_id)]}}]
        )

        endpoint = f"/work_packages?filters={quote(filters)}&pageSize={DEFAULT_PAGE_SIZE}"
        result = await self._request("GET", endpoint)

        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []

        # If descendants requested, recursively fetch children
        if include_descendants:
            all_children = result["_embedded"]["elements"].copy()
            
            for child in result["_embedded"]["elements"]:
                child_id = child.get("id")
                if child_id:
                    descendants = await self.list_work_package_children(
                        child_id, include_descendants=True
                    )
                    all_children.extend(descendants["_embedded"]["elements"])
            
            result["_embedded"]["elements"] = all_children
            result["total"] = len(all_children)

        return result

    async def list_work_package_relations(self, filters: Optional[str] = None) -> Dict:
        """
        List work package relations.

        Args:
            filters: Optional JSON-encoded filter string

        Returns:
            Dict: API response containing relations
        """
        endpoint = "/relations"
        query_params = [f"pageSize={DEFAULT_PAGE_SIZE}"]
        
        if filters:
            encoded_filters = quote(filters)
            query_params.append(f"filters={encoded_filters}")
            
        if query_params:
            endpoint += "?" + "&".join(query_params)

        result = await self._request("GET", endpoint)

        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []

        return result

    async def get_work_package_relation(self, relation_id: int) -> Dict:
        """
        Retrieve a specific work package relation by ID.

        Args:
            relation_id: The relation ID

        Returns:
            Dict: Relation data
        """
        return await self._request("GET", f"/relations/{relation_id}")

    async def create_work_package_relation(self, data: Dict) -> Dict:
        """
        Create a relationship between work packages.

        Args:
            data: Relation data including from_id, to_id, relation_type, lag

        Returns:
            Dict: Created relation data
        """
        payload = {"_links": {}}

        if "from_id" in data:
            payload["_links"]["from"] = {
                "href": f"/api/v3/work_packages/{data['from_id']}"
            }
        if "to_id" in data:
            payload["_links"]["to"] = {"href": f"/api/v3/work_packages/{data['to_id']}"}
        if "relation_type" in data:
            payload["type"] = data["relation_type"]
        if "lag" in data:
            payload["lag"] = data["lag"]
        if "description" in data:
            payload["description"] = data["description"]

        return await self._request("POST", f"/work_packages/{data['from_id']}/relations", payload)

    async def update_work_package_relation(
        self, relation_id: int, data: Dict
    ) -> Dict:
        """
        Update an existing work package relation.

        Args:
            relation_id: The relation ID
            data: Update data including relation_type, lag, description

        Returns:
            Dict: Updated relation data
        """
        payload = {}

        if "relation_type" in data:
            payload["type"] = data["relation_type"]
        if "lag" in data:
            payload["lag"] = data["lag"]
        if "description" in data:
            payload["description"] = data["description"]

        return await self._request("PATCH", f"/relations/{relation_id}", payload)

    async def delete_work_package_relation(self, relation_id: int) -> bool:
        """
        Delete a work package relation.

        Args:
            relation_id: The relation ID

        Returns:
            bool: True if deletion was successful
        """
        await self._request("DELETE", f"/relations/{relation_id}")
        return True

    async def get_queries(
        self, 
        project_id: Optional[int] = None,
        filters: Optional[List[Dict]] = None,
        sort_by: Optional[List[List[str]]] = None,
        page_size: int = 100,
        offset: int = 0
    ) -> Dict:
        """
        List available queries/views with advanced filtering.

        Args:
            project_id: Optional project ID to filter queries
            filters: Optional API filter array (e.g., [{"id": {...}}, {"updatedAt": {...}}])
            sort_by: Optional sort criteria (e.g., [["updated_at", "desc"]])
            page_size: Results per page (default 100, max 100)
            offset: Pagination offset (default 0)

        Returns:
            Dict: API response containing queries with pagination info
        """
        # Build query parameters
        params_list = []
        
        # Build filter JSON
        filter_list = filters or []
        if project_id:
            filter_list.append({
                "project": {
                    "operator": "=",
                    "values": [str(project_id)]
                }
            })
        
        if filter_list:
            params_list.append(f"filters={quote(json.dumps(filter_list))}")
        
        # Sort order (if specified)
        if sort_by:
            params_list.append(f"sortBy={quote(json.dumps(sort_by))}")
        
        # Pagination
        params_list.append(f"pageSize={min(page_size, 100)}")
        params_list.append(f"offset={offset}")
        
        # Build endpoint with query string
        endpoint = f"/queries?{'&'.join(params_list)}"
        
        result = await self._request("GET", endpoint)

        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []

        return result

    async def get_query(self, query_id: int, project_id: Optional[int] = None) -> Dict:
        """
        Retrieve a specific query/view by ID.

        Args:
            query_id: The query ID
            project_id: Optional project ID for project-scoped queries

        Returns:
            Dict: Query data
        """
        # Try project-scoped endpoint first if project_id provided
        if project_id:
            try:
                return await self._request("GET", f"/projects/{project_id}/queries/{query_id}")
            except Exception:
                pass  # Fall back to global endpoint
        
        # Try global endpoint
        return await self._request("GET", f"/queries/{query_id}")

    async def get_query_results(self, query_id: int, project_id: Optional[int] = None) -> Dict:
        """
        Get work packages matching a query/view by using the query's results link.
        
        The OpenProject API provides a 'results' link in the query metadata that includes
        all filters, sorting, and column configurations.

        Args:
            query_id: The query ID to execute
            project_id: Optional project ID to scope the query

        Returns:
            Dict: API response containing filtered work packages
        """
        # Get the query metadata to extract the results link
        try:
            query = await self.get_query(query_id, project_id)
            results_href = query.get('_links', {}).get('results', {}).get('href')
            
            if not results_href:
                logger.warning(f"Query {query_id} has no results link. Returning empty results.")
                return {"_embedded": {"elements": []}}
            
            # The results href includes /api/v3 prefix, but _request() adds it automatically
            # So we need to strip /api/v3 from the beginning
            if results_href.startswith('/api/v3'):
                endpoint = results_href[7:]  # Remove '/api/v3' prefix
            else:
                endpoint = results_href
            
            # Call the endpoint with all the query's filters and settings
            result = await self._request("GET", endpoint)
            
        except Exception as e:
            logger.error(f"Error getting query results for query {query_id}: {e}")
            return {"_embedded": {"elements": []}}
        
        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []

        return result

    async def get_time_entries(self, filters: Optional[str] = None) -> Dict:
        """
        Retrieve time entries.

        Args:
            filters: Optional JSON-encoded filter string

        Returns:
            Dict: API response containing time entries
        """
        endpoint = f"/time_entries?pageSize={DEFAULT_PAGE_SIZE}"
        
        if filters:
            encoded_filters = quote(filters)
            endpoint += f"&filters={encoded_filters}"

        result = await self._request("GET", endpoint)

        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []

        return result

    async def create_time_entry(self, data: Dict) -> Dict:
        """
        Create a new time entry.

        Args:
            data: Time entry data including work package, hours, etc.

        Returns:
            Dict: Created time entry data
        """
        payload = {}

        if "work_package_id" in data:
            payload["_links"] = {
                "workPackage": {
                    "href": f"/api/v3/work_packages/{data['work_package_id']}"
                }
            }
        if "hours" in data:
            payload["hours"] = f"PT{data['hours']}H"
        if "spent_on" in data:
            payload["spentOn"] = data["spent_on"]
        if "comment" in data:
            payload["comment"] = {"raw": data["comment"]}
        if "activity_id" in data:
            if "_links" not in payload:
                payload["_links"] = {}
            payload["_links"]["activity"] = {
                "href": f"/api/v3/time_entries/activities/{data['activity_id']}"
            }

        return await self._request("POST", "/time_entries", payload)

    async def update_time_entry(self, time_entry_id: int, data: Dict) -> Dict:
        """
        Update an existing time entry.

        Args:
            time_entry_id: The time entry ID
            data: Update data including fields to modify

        Returns:
            Dict: Updated time entry data
        """
        current_te = await self._request("GET", f"/time_entries/{time_entry_id}")

        payload = {"lockVersion": current_te.get("lockVersion", 0)}

        if "hours" in data:
            payload["hours"] = f"PT{data['hours']}H"
        if "spent_on" in data:
            payload["spentOn"] = data["spent_on"]
        if "comment" in data:
            payload["comment"] = {"raw": data["comment"]}
        if "activity_id" in data:
            if "_links" not in payload:
                payload["_links"] = {}
            payload["_links"]["activity"] = {
                "href": f"/api/v3/time_entries/activities/{data['activity_id']}"
            }

        return await self._request("PATCH", f"/time_entries/{time_entry_id}", payload)

    async def delete_time_entry(self, time_entry_id: int) -> bool:
        """
        Delete a time entry.

        Args:
            time_entry_id: The time entry ID

        Returns:
            bool: True if successful
        """
        await self._request("DELETE", f"/time_entries/{time_entry_id}")
        return True

    async def get_time_entry_activities(self) -> Dict:
        """
        Retrieve available time entry activities.

        Returns:
            Dict: API response containing activities
        """
        result = await self._request("GET", f"/time_entry_activities?pageSize={DEFAULT_PAGE_SIZE}")

        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []

        return result

    async def get_versions(self, project_id: Optional[int] = None) -> Dict:
        """
        Retrieve project versions.

        Args:
            project_id: Optional project ID to filter versions by project

        Returns:
            Dict: API response containing versions
        """
        if project_id:
            endpoint = f"/projects/{project_id}/versions?pageSize={DEFAULT_PAGE_SIZE}"
        else:
            endpoint = f"/versions?pageSize={DEFAULT_PAGE_SIZE}"

        result = await self._request("GET", endpoint)

        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []

        return result

    async def create_version(self, project_id: int, data: Dict) -> Dict:
        """
        Create a new project version.

        Args:
            project_id: The project ID
            data: Version data including name, description, etc.

        Returns:
            Dict: Created version data
        """
        payload = {
            "_links": {"definingProject": {"href": f"/api/v3/projects/{project_id}"}}
        }

        if "name" in data:
            payload["name"] = data["name"]
        if "description" in data:
            payload["description"] = {"raw": data["description"]}
        if "start_date" in data:
            payload["startDate"] = data["start_date"]
        if "end_date" in data:
            payload["endDate"] = data["end_date"]
        if "status" in data:
            payload["status"] = data["status"]

        return await self._request("POST", "/versions", payload)

    async def get_memberships(
        self, project_id: Optional[int] = None, user_id: Optional[int] = None
    ) -> Dict:
        """
        Retrieve memberships.

        Args:
            project_id: Optional project ID to filter memberships by project
            user_id: Optional user ID to filter memberships by user

        Returns:
            Dict: API response containing memberships
        """
        endpoint = f"/memberships?pageSize={DEFAULT_PAGE_SIZE}"

        filters = []
        if project_id:
            filters.append({"project": {"operator": "=", "values": [str(project_id)]}})
        if user_id:
            filters.append({"user": {"operator": "=", "values": [str(user_id)]}})

        if filters:
            filter_string = quote(json.dumps(filters))
            endpoint += f"&filters={filter_string}"

        result = await self._request("GET", endpoint)

        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []

        return result

    async def get_membership(self, membership_id: int) -> Dict:
        """
        Retrieve a specific membership by ID.

        Args:
            membership_id: The membership ID

        Returns:
            Dict: Membership data
        """
        return await self._request("GET", f"/memberships/{membership_id}")

    async def create_membership(self, data: Dict) -> Dict:
        """
        Create a new membership.

        Args:
            data: Membership data including project, user/group, and roles

        Returns:
            Dict: Created membership data
        """
        payload = {"_links": {}}

        if "project_id" in data:
            payload["_links"]["project"] = {
                "href": f"/api/v3/projects/{data['project_id']}"
            }
        if "user_id" in data:
            payload["_links"]["principal"] = {
                "href": f"/api/v3/users/{data['user_id']}"
            }
        elif "group_id" in data:
            payload["_links"]["principal"] = {
                "href": f"/api/v3/groups/{data['group_id']}"
            }
        if "role_ids" in data:
            payload["_links"]["roles"] = [
                {"href": f"/api/v3/roles/{role_id}"} for role_id in data["role_ids"]
            ]
        elif "role_id" in data:
            payload["_links"]["roles"] = [{"href": f"/api/v3/roles/{data['role_id']}"}]
        if "notification_message" in data:
            payload["notificationMessage"] = {"raw": data["notification_message"]}

        return await self._request("POST", "/memberships", payload)

    async def update_membership(self, membership_id: int, data: Dict) -> Dict:
        """
        Update an existing membership.

        Args:
            membership_id: The membership ID
            data: Update data including fields to modify

        Returns:
            Dict: Updated membership data
        """
        try:
            current_membership = await self.get_membership(membership_id)
            lock_version = current_membership.get("lockVersion", 0)
        except:
            lock_version = 0

        payload = {"lockVersion": lock_version}

        if "role_ids" in data:
            if "_links" not in payload:
                payload["_links"] = {}
            payload["_links"]["roles"] = [
                {"href": f"/api/v3/roles/{role_id}"} for role_id in data["role_ids"]
            ]
        elif "role_id" in data:
            if "_links" not in payload:
                payload["_links"] = {}
            payload["_links"]["roles"] = [{"href": f"/api/v3/roles/{data['role_id']}"}]
        if "notification_message" in data:
            payload["notificationMessage"] = {"raw": data["notification_message"]}

        return await self._request("PATCH", f"/memberships/{membership_id}", payload)

    async def delete_membership(self, membership_id: int) -> bool:
        """
        Delete a membership.

        Args:
            membership_id: The membership ID

        Returns:
            bool: True if successful
        """
        await self._request("DELETE", f"/memberships/{membership_id}")
        return True

    async def get_project_members(self, project_id: int) -> Dict:
        """
        List all members of a specific project.

        Args:
            project_id: The project ID

        Returns:
            Dict: API response containing project members
        """
        filters = [{"project": {"operator": "=", "values": [str(project_id)]}}]
        filter_string = quote(json.dumps(filters))
        endpoint = f"/memberships?pageSize={DEFAULT_PAGE_SIZE}&filters={filter_string}"

        result = await self._request("GET", endpoint)

        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []

        return result

    async def get_user_projects(self, user_id: int) -> Dict:
        """
        List all projects a specific user is assigned to.

        Args:
            user_id: The user ID

        Returns:
            Dict: API response containing user's projects via memberships
        """
        filters = [{"principal": {"operator": "=", "values": [str(user_id)]}}]
        filter_string = quote(json.dumps(filters))
        endpoint = f"/memberships?pageSize={DEFAULT_PAGE_SIZE}&filters={filter_string}"

        result = await self._request("GET", endpoint)

        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []

        return result

    async def get_roles(self) -> Dict:
        """
        Retrieve available roles.

        Returns:
            Dict: API response containing roles
        """
        result = await self._request("GET", f"/roles?pageSize={DEFAULT_PAGE_SIZE}")

        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []

        return result

    async def get_role(self, role_id: int) -> Dict:
        """
        Retrieve a specific role by ID.

        Args:
            role_id: The role ID

        Returns:
            Dict: Role data
        """
        return await self._request("GET", f"/roles/{role_id}")

    async def get_users(self, filters: Optional[str] = None) -> Dict:
        """
        Retrieve all users with optional filtering.

        Args:
            filters: Optional JSON-encoded filter string for status, name, etc.

        Returns:
            Dict: API response containing users in _embedded.elements
        """
        from urllib.parse import quote
        
        endpoint = "/users"
        query_params = []
        
        if filters:
            encoded_filters = quote(filters)
            query_params.append(f"filters={encoded_filters}")
        
        query_params.append(f"pageSize={DEFAULT_PAGE_SIZE}")
        
        if query_params:
            endpoint += "?" + "&".join(query_params)

        result = await self._request("GET", endpoint)

        # Ensure proper response structure
        if "_embedded" not in result:
            result["_embedded"] = {"elements": []}
        elif "elements" not in result.get("_embedded", {}):
            result["_embedded"]["elements"] = []

        return result

    async def get_user(self, user_id: int) -> Dict:
        """
        Retrieve a specific user by ID.

        Args:
            user_id: The user ID

        Returns:
            Dict: User data
        """
        return await self._request("GET", f"/users/{user_id}")
