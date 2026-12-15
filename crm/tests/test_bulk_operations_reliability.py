# Copyright (c) 2026, Smrikaam and contributors
# For license information, please see license.txt

import time
from unittest.mock import MagicMock, patch

import frappe
from frappe.tests import IntegrationTestCase


class TestBulkOperationsReliability(IntegrationTestCase):
	def setUp(self):
		super().setUp()
		frappe.set_user("Administrator")

	def _create_test_contact(self, first_name: str, email: str | None = None) -> str:
		doc = frappe.get_doc(
			{
				"doctype": "Contact",
				"first_name": first_name,
				"last_name": "BulkTest",
				"email_id": email or "",
			}
		)
		if email:
			doc.append("email_ids", {"email_id": email, "is_primary": 1})
		doc.insert(ignore_permissions=True)
		return doc.name

	def test_bulk_email_enqueues_large_batch_and_deduplicates(self):
		""">20 recipients enqueues background job; <=20 runs sync with personalization, dedup & error isolation."""
		from crm.api.daily_allocation import _execute_bulk_email_job, send_bulk_email

		c1 = self._create_test_contact("Alice", f"alice.{frappe.generate_hash(length=5)}@example.com")
		c2 = self._create_test_contact(
			"Bob", frappe.db.get_value("Contact", c1, "email_id")
		)  # duplicate email
		c_bad = self._create_test_contact("BadEmail", None)
		frappe.db.set_value("Contact", c_bad, "email_id", "not-an-email", update_modified=False)
		c_missing = self._create_test_contact("NoEmail", None)

		mock_acc = MagicMock()
		with (
			patch(
				"frappe.email.doctype.email_account.email_account.EmailAccount.find_outgoing",
				return_value=mock_acc,
			),
			patch("frappe.enqueue") as mock_enqueue,
		):
			# 200 recipients -> queued in background
			many_ids = [f"CON-MOCK-{i}" for i in range(200)]
			res_200 = send_bulk_email(
				doctype="Contact",
				names=many_ids,
				subject="Hello {{ recipient_first_name }}",
				content="<p>Hi {{ recipient_first_name }} from {{ sender_name }}</p>",
			)
			self.assertTrue(res_200["queued"])
			self.assertEqual(res_200["total"], 200)
			mock_enqueue.assert_called_once()

		# Execute sync job on mixed valid, duplicate, invalid, missing
		with patch("frappe.core.doctype.communication.communication.Communication.send_email") as mock_send:
			res_job = _execute_bulk_email_job(
				doctype="Contact",
				names=[c1, c1, c2, c_bad, c_missing],
				subject="Hi {{ recipient_first_name }}",
				base_content="<p>Hello {{ recipient_first_name }} by {{ sender_name }}</p>",
				user="Administrator",
				user_email="admin@example.com",
				user_fullname="Admin User",
				batch_size=2,
			)
			self.assertEqual(res_job["sent"], 1)
			self.assertEqual(
				res_job["skipped"], 4
			)  # duplicate c1, duplicate c2, invalid email, missing email
			self.assertEqual(res_job["failed"], 0)
			mock_send.assert_called_once()

			comm_subject = frappe.db.get_value(
				"Communication",
				{"reference_name": c1, "communication_medium": "Email"},
				"subject",
			)
			self.assertEqual(comm_subject, "Hi Alice")

	def test_bulk_email_template_error_isolated(self):
		"""Template syntax error fails only that recipient and never sends raw Jinja."""
		from crm.api.daily_allocation import _execute_bulk_email_job

		c1 = self._create_test_contact("Carol", f"carol.{frappe.generate_hash(length=5)}@example.com")
		with patch("frappe.core.doctype.communication.communication.Communication.send_email") as mock_send:
			res = _execute_bulk_email_job(
				doctype="Contact",
				names=[c1],
				subject="Hi {{ unclosed_var ",
				base_content="<p>Body</p>",
				user="Administrator",
				user_email="admin@example.com",
				user_fullname="Admin User",
			)
			self.assertEqual(res["sent"], 0)
			self.assertEqual(res["failed"], 1)
			mock_send.assert_not_called()

	def test_email_queue_bulk_send_enqueues_and_prevents_false_sent_status(self):
		"""Email Queue bulk send enqueues background job and never marks incomplete sends as Sent."""
		from crm.api.daily_allocation import _execute_bulk_email_queue_job, bulk_send_email_queue

		eq_ok = frappe.get_doc(
			{
				"doctype": "Email Queue",
				"sender": "sender@example.com",
				"message": "Subject: Test\n\nBody",
				"status": "Not Sent",
				"recipients": [{"recipient": "r1@example.com", "status": "Not Sent"}],
			}
		).insert(ignore_permissions=True)
		eq_incomplete = frappe.get_doc(
			{
				"doctype": "Email Queue",
				"sender": "sender@example.com",
				"message": "Subject: Test 2\n\nBody",
				"status": "Not Sent",
				"recipients": [{"recipient": "r2@example.com", "status": "Not Sent"}],
			}
		).insert(ignore_permissions=True)
		eq_sent = frappe.get_doc(
			{
				"doctype": "Email Queue",
				"sender": "sender@example.com",
				"message": "Subject: Already Sent\n\nBody",
				"status": "Sent",
				"recipients": [{"recipient": "r3@example.com", "status": "Sent"}],
			}
		).insert(ignore_permissions=True)

		with patch("frappe.enqueue") as mock_enqueue:
			res = bulk_send_email_queue([eq_ok.name, eq_incomplete.name, eq_sent.name])
			self.assertTrue(res["queued"])
			self.assertEqual(res["eligible"], 2)
			self.assertEqual(res["skipped"], 1)
			mock_enqueue.assert_called_once()

		def fake_send(self_doc, force_send=True):
			if self_doc.name == eq_ok.name:
				frappe.db.set_value("Email Queue", self_doc.name, "status", "Sent", update_modified=False)
			elif self_doc.name == eq_incomplete.name:
				# Simulate interrupted send leaving record in 'Sending'
				frappe.db.set_value("Email Queue", self_doc.name, "status", "Sending", update_modified=False)

		with patch("frappe.email.doctype.email_queue.email_queue.EmailQueue.send", new=fake_send):
			job_res = _execute_bulk_email_queue_job(
				eligible_names=[eq_ok.name, eq_incomplete.name],
				batch_size=1,
			)
			self.assertEqual(job_res["sent"], 1)
			self.assertEqual(job_res["failed"], 1)
			self.assertEqual(frappe.db.get_value("Email Queue", eq_ok.name, "status"), "Sent")
			# Stuck 'Sending' record marked Error for manual review (never falsely marked Sent)
			self.assertEqual(frappe.db.get_value("Email Queue", eq_incomplete.name, "status"), "Error")

	def test_bulk_assign_contacts_idempotent_and_authorized(self):
		"""Bulk assign prevents duplicate submissions, skips already-assigned, and checks permissions."""
		from crm.api.contact import get_contact_tab_counts
		from crm.api.doc import bulk_assign_documents

		target_user = f"assignee_{frappe.generate_hash(length=5)}@example.com"
		frappe.get_doc(
			{
				"doctype": "User",
				"email": target_user,
				"first_name": "Sam",
				"last_name": "Walker",
				"enabled": 1,
				"send_welcome_email": 0,
				"roles": [{"role": "Sales User"}],
			}
		).insert(ignore_permissions=True)

		contacts = [
			self._create_test_contact(f"Prospect{i}", f"p{i}.{frappe.generate_hash(length=5)}@example.com")
			for i in range(5)
		]

		req_id = f"req-{frappe.generate_hash(length=6)}"
		res1 = bulk_assign_documents(
			doctype="Contact",
			names=[*contacts, "NON-EXISTENT-CONTACT"],
			assign_to=[target_user],
			request_id=req_id,
		)
		self.assertFalse(res1["duplicate"])
		self.assertEqual(res1["assigned"], 5)
		self.assertEqual(res1["failed"], 1)

		# Duplicate submission with same request_id must not re-assign
		res_dup = bulk_assign_documents(
			doctype="Contact",
			names=contacts,
			assign_to=[target_user],
			request_id=req_id,
		)
		self.assertTrue(res_dup["duplicate"])

		# New request_id on already-assigned contacts must skip without duplicate ToDos
		res_skip = bulk_assign_documents(
			doctype="Contact",
			names=contacts,
			assign_to=[target_user],
			request_id=f"req2-{frappe.generate_hash(length=6)}",
		)
		self.assertEqual(res_skip["assigned"], 0)
		self.assertEqual(res_skip["skipped"], 5)

		open_todos = frappe.db.count(
			"ToDo",
			{
				"reference_type": "Contact",
				"reference_name": ["in", contacts],
				"allocated_to": target_user,
				"status": "Open",
			},
		)
		self.assertEqual(open_todos, 5)

		# Measure single-query tab counts timing
		t0 = time.perf_counter()
		counts = get_contact_tab_counts()
		elapsed_ms = (time.perf_counter() - t0) * 1000
		self.assertIn("unassigned", counts)
		self.assertIn("assigned", counts)
		self.assertLess(elapsed_ms, 2000)

		# Guest / unauthorized user rejected
		frappe.set_user("Guest")
		with self.assertRaises(frappe.PermissionError):
			bulk_assign_documents(doctype="Contact", names=contacts, assign_to=[target_user])
		frappe.set_user("Administrator")

	def _make_email_queue(self, recipient: str, status: str = "Not Sent") -> str:
		doc = frappe.get_doc(
			{
				"doctype": "Email Queue",
				"sender": "sender@example.com",
				"message": "Subject: Retry Test\n\nBody",
				"status": status,
				"recipients": [
					{"recipient": recipient, "status": "Sent" if status == "Sent" else "Not Sent"}
				],
			}
		).insert(ignore_permissions=True)
		return doc.name

	def test_email_queue_timeout_never_retries_while_pre_delivery_421_and_conn_retry_safely(self):
		"""Timeout after SMTP send never retries; pre-delivery connection/421 retries once after reload; Sent is skipped."""
		from crm.api.daily_allocation import _execute_bulk_email_queue_job, bulk_send_email_queue

		eq_timeout_uncertain = self._make_email_queue("timeout_uncertain@example.com")
		eq_timeout_already_sent = self._make_email_queue("timeout_sent@example.com")
		eq_conn_fail = self._make_email_queue("conn@example.com")
		eq_421 = self._make_email_queue("421@example.com")
		eq_already_sent = self._make_email_queue("sent@example.com", status="Sent")

		call_counts: dict[str, int] = {}

		def fake_send(self_doc, force_send=True):
			call_counts[self_doc.name] = call_counts.get(self_doc.name, 0) + 1
			if self_doc.name == eq_timeout_uncertain:
				raise TimeoutError("SMTP socket timed out waiting for QUIT response")
			if self_doc.name == eq_timeout_already_sent:
				frappe.db.set_value("Email Queue", self_doc.name, "status", "Sent", update_modified=False)
				frappe.db.commit()
				raise TimeoutError("timed out after DATA")
			if self_doc.name == eq_conn_fail:
				if call_counts[self_doc.name] == 1:
					raise ConnectionRefusedError("Connection refused before handshake")
				frappe.db.set_value("Email Queue", self_doc.name, "status", "Sent", update_modified=False)
			if self_doc.name == eq_421:
				if call_counts[self_doc.name] == 1:
					raise Exception("421 4.3.2 Service not available, try again later")
				frappe.db.set_value("Email Queue", self_doc.name, "status", "Sent", update_modified=False)

		with patch("frappe.email.doctype.email_queue.email_queue.EmailQueue.send", new=fake_send):
			job_res = _execute_bulk_email_queue_job(
				eligible_names=[
					eq_timeout_uncertain,
					eq_timeout_already_sent,
					eq_conn_fail,
					eq_421,
					eq_already_sent,
				],
				batch_size=5,
			)

		# Timeout cases: NEVER called more than once
		self.assertEqual(call_counts.get(eq_timeout_uncertain), 1)
		self.assertEqual(call_counts.get(eq_timeout_already_sent), 1)
		self.assertEqual(
			frappe.db.get_value("Email Queue", eq_timeout_uncertain, "status"),
			"Error",
		)
		self.assertIn(
			"Uncertain SMTP delivery outcome (timeout)",
			frappe.db.get_value("Email Queue", eq_timeout_uncertain, "error") or "",
		)
		self.assertEqual(
			frappe.db.get_value("Email Queue", eq_timeout_already_sent, "status"),
			"Sent",
		)

		# Verify Frappe's native Email Queue scheduler CANNOT auto-resend uncertain timeout record
		from frappe.email.doctype.email_queue.email_queue import EmailQueue

		timeout_doc = EmailQueue.find(eq_timeout_uncertain)
		self.assertFalse(timeout_doc.is_to_be_sent())
		self.assertFalse(timeout_doc.claim())

		# Normal Not Sent and safely retryable Partially Sent records still remain eligible
		eq_normal = self._make_email_queue("normal_not_sent@example.com", status="Not Sent")
		eq_partial = self._make_email_queue("normal_partial@example.com", status="Partially Sent")
		self.assertTrue(EmailQueue.find(eq_normal).is_to_be_sent())
		self.assertTrue(EmailQueue.find(eq_partial).is_to_be_sent())

		# Pre-delivery connection refused & 421: retried once and succeeded
		self.assertEqual(call_counts.get(eq_conn_fail), 2)
		self.assertEqual(call_counts.get(eq_421), 2)
		self.assertEqual(frappe.db.get_value("Email Queue", eq_conn_fail, "status"), "Sent")
		self.assertEqual(frappe.db.get_value("Email Queue", eq_421, "status"), "Sent")

		# Already Sent: skipped and never sent again
		self.assertEqual(call_counts.get(eq_already_sent, 0), 0)
		self.assertEqual(job_res["sent"], 3)
		self.assertEqual(job_res["failed"], 1)
		self.assertEqual(job_res["skipped"], 1)

		# Re-running bulk_send_email_queue on Sent and uncertain-Error records skips all of them
		res_requeue = bulk_send_email_queue([eq_conn_fail, eq_421, eq_already_sent, eq_timeout_uncertain])
		self.assertEqual(res_requeue["eligible"], 0)
		self.assertEqual(res_requeue["skipped"], 4)

	def test_job_status_token_ownership_and_expiry_enforcement(self):
		"""Only job owner or System Manager/Administrator can poll job status; invalid/expired tokens raise DoesNotExistError."""
		from crm.api.daily_allocation import get_bulk_email_queue_status, get_bulk_email_status

		owner_user = f"job_owner_{frappe.generate_hash(length=5)}@example.com"
		other_user = f"job_other_{frappe.generate_hash(length=5)}@example.com"
		for email in (owner_user, other_user):
			if not frappe.db.exists("User", email):
				frappe.get_doc(
					{
						"doctype": "User",
						"email": email,
						"first_name": "Sales",
						"enabled": 1,
						"send_welcome_email": 0,
						"roles": [{"role": "Sales User"}],
					}
				).insert(ignore_permissions=True)

		token_email = f"tok_{frappe.generate_hash(length=8)}"
		token_queue = f"tokq_{frappe.generate_hash(length=8)}"
		frappe.cache.set_value(
			f"crm_bulk_email_status:{token_email}",
			{"job_token": token_email, "owner": owner_user, "sent": 5, "done": True},
			expires_in_sec=300,
		)
		frappe.cache.set_value(
			f"crm_email_queue_bulk_status:{token_queue}",
			{"job_token": token_queue, "owner": owner_user, "sent": 3, "done": True},
			expires_in_sec=300,
		)

		# 1. Owner can access their own jobs (and owner field is not leaked)
		frappe.set_user(owner_user)
		s1 = get_bulk_email_status(token_email)
		s2 = get_bulk_email_queue_status(token_queue)
		self.assertEqual(s1["sent"], 5)
		self.assertNotIn("owner", s1)
		self.assertEqual(s2["sent"], 3)
		self.assertNotIn("owner", s2)

		# 2. Different user is rejected with PermissionError
		frappe.set_user(other_user)
		with self.assertRaises(frappe.PermissionError):
			get_bulk_email_status(token_email)
		with self.assertRaises(frappe.PermissionError):
			get_bulk_email_queue_status(token_queue)

		# 3. Administrator can access
		frappe.set_user("Administrator")
		self.assertEqual(get_bulk_email_status(token_email)["sent"], 5)
		self.assertEqual(get_bulk_email_queue_status(token_queue)["sent"], 3)

		# 4. Invalid / expired token raises DoesNotExistError
		with self.assertRaises(frappe.DoesNotExistError):
			get_bulk_email_status("nonexistent-token-xyz")
		with self.assertRaises(frappe.DoesNotExistError):
			get_bulk_email_queue_status("nonexistent-token-xyz")

	def test_personalized_bulk_email_import_intersection_dedup_signature_and_security(self):
		"""Personalized import sends only to CRM-selected intersection, deduplicates, appends signature once, and enforces permissions."""
		import base64

		from crm.api.daily_allocation import (
			preview_personalized_bulk_email,
			send_personalized_bulk_email,
		)

		c_alex = self._create_test_contact("Alex", f"alex.{frappe.generate_hash(length=5)}@example.com")
		c_maria = self._create_test_contact("Maria", f"maria.{frappe.generate_hash(length=5)}@example.com")
		c_john = self._create_test_contact("John", f"john.{frappe.generate_hash(length=5)}@example.com")
		c_unselected = self._create_test_contact(
			"Unselected", f"unselected.{frappe.generate_hash(length=5)}@example.com"
		)

		alex_email = frappe.db.get_value("Contact", c_alex, "email_id")
		maria_email = frappe.db.get_value("Contact", c_maria, "email_id")
		unselected_email = frappe.db.get_value("Contact", c_unselected, "email_id")

		sig_table = '<table class="signature-shell"><tr><td>Best, Sam</td></tr></table>'
		csv_text = (
			"Email Address,Subject,Email Content\n"
			f"  {alex_email.upper()}  ,Partnership Opportunity,Hi Alex first\n"
			f"{alex_email},Duplicate Subject,Should be ignored\n"
			f"{maria_email},AI Collaboration,<p>Hi Maria</p>{sig_table}\n"
			f"{unselected_email},Should Not Send,Not selected in CRM\n"
			"bad-email-address,Bad Row,Invalid email\n"
		)
		csv_b64 = base64.b64encode(csv_text.encode("utf-8")).decode("ascii")

		# Missing mandatory columns raises ValidationError
		bad_csv_b64 = base64.b64encode(b"Email Address,Subject\na@example.com,Hi\n").decode("ascii")
		with self.assertRaises(frappe.ValidationError):
			preview_personalized_bulk_email("Contact", [c_alex], bad_csv_b64, "missing.csv")

		# Preview with strict intersection
		with patch("crm.api.daily_allocation.get_clean_user_signature", return_value=sig_table):
			preview = preview_personalized_bulk_email(
				doctype="Contact",
				names=[c_alex, c_maria, c_john],
				file_content_b64=csv_b64,
				filename="personalized.csv",
			)

		self.assertEqual(preview["summary"]["total_crm_selected"], 3)
		self.assertEqual(preview["summary"]["matched_count"], 2)
		self.assertEqual(preview["summary"]["skipped_not_in_file"], 1)  # c_john
		self.assertEqual(preview["summary"]["skipped_duplicate"], 1)  # duplicate alex
		self.assertEqual(preview["summary"]["invalid_rows_count"], 1)  # bad-email-address
		self.assertEqual(preview["summary"]["not_in_crm_count"], 1)  # c_unselected

		# Signature appended once to Alex, and not duplicated on Maria
		by_email = {m["email"].lower(): m for m in preview["matched_preview"]}
		self.assertEqual(by_email[alex_email.lower()]["subject"], "Partnership Opportunity")
		self.assertEqual(by_email[alex_email.lower()]["content_with_signature"].count("signature-shell"), 1)
		self.assertEqual(by_email[maria_email.lower()]["content_with_signature"].count("signature-shell"), 1)

		# Another user cannot use this import_token
		other_user = f"other_imp_{frappe.generate_hash(length=5)}@example.com"
		if not frappe.db.exists("User", other_user):
			frappe.get_doc(
				{
					"doctype": "User",
					"email": other_user,
					"first_name": "Other",
					"enabled": 1,
					"send_welcome_email": 0,
					"roles": [{"role": "Sales User"}],
				}
			).insert(ignore_permissions=True)

		mock_acc = MagicMock()
		frappe.set_user(other_user)
		with (
			patch(
				"frappe.email.doctype.email_account.email_account.EmailAccount.find_outgoing",
				return_value=mock_acc,
			),
			self.assertRaises(frappe.PermissionError),
		):
			send_personalized_bulk_email(
				doctype="Contact",
				names=[c_alex, c_maria],
				import_token=preview["import_token"],
			)

		# Back to Administrator: send + duplicate request_id protection
		frappe.set_user("Administrator")
		req_id = f"pers-req-{frappe.generate_hash(length=6)}"
		with (
			patch(
				"frappe.email.doctype.email_account.email_account.EmailAccount.find_outgoing",
				return_value=mock_acc,
			),
			patch("crm.api.daily_allocation.get_clean_user_signature", return_value=sig_table),
			patch("frappe.core.doctype.communication.communication.Communication.send_email") as mock_send,
		):
			send_res = send_personalized_bulk_email(
				doctype="Contact",
				names=[c_alex, c_maria, c_john],
				import_token=preview["import_token"],
				request_id=req_id,
			)
			self.assertTrue(send_res["success"])
			self.assertEqual(send_res["sent"], 2)
			self.assertEqual(mock_send.call_count, 2)

			# Duplicate click with same request_id must not resend
			dup_res = send_personalized_bulk_email(
				doctype="Contact",
				names=[c_alex, c_maria, c_john],
				import_token=preview["import_token"],
				request_id=req_id,
			)
			self.assertTrue(dup_res.get("duplicate"))
			self.assertEqual(mock_send.call_count, 2)

		# Verify each Contact got its own subject and non-duplicated signature, and c_john / c_unselected got none
		self.assertEqual(
			frappe.db.get_value("Communication", {"reference_name": c_alex}, "subject"),
			"Partnership Opportunity",
		)
		self.assertEqual(
			frappe.db.get_value("Communication", {"reference_name": c_maria}, "subject"),
			"AI Collaboration",
		)
		self.assertIsNone(frappe.db.get_value("Communication", {"reference_name": c_john}, "name"))
		self.assertIsNone(frappe.db.get_value("Communication", {"reference_name": c_unselected}, "name"))

		# Guest rejected
		frappe.set_user("Guest")
		with self.assertRaises(frappe.PermissionError):
			preview_personalized_bulk_email("Contact", [c_alex], csv_b64, "personalized.csv")
		frappe.set_user("Administrator")

	def test_personalized_bulk_email_xlsx_and_background_enqueue(self):
		"""XLSX files parse with custom column mapping and >20 matched recipients enqueue onto long queue."""
		import base64
		import io

		import openpyxl

		from crm.api.daily_allocation import (
			preview_personalized_bulk_email,
			send_personalized_bulk_email,
		)

		contacts = [
			self._create_test_contact(f"Xlsx{i}", f"xlsx{i}.{frappe.generate_hash(length=5)}@example.com")
			for i in range(22)
		]

		wb = openpyxl.Workbook()
		ws = wb.active
		ws.append(["Recipient Email", "Custom Subject", "Body"])
		for i, cid in enumerate(contacts):
			email = frappe.db.get_value("Contact", cid, "email_id")
			ws.append([email, f"Subj {i}", f"Hello user {i}"])
		buf = io.BytesIO()
		wb.save(buf)
		xlsx_b64 = base64.b64encode(buf.getvalue()).decode("ascii")

		preview = preview_personalized_bulk_email(
			doctype="Contact",
			names=contacts,
			file_content_b64=xlsx_b64,
			filename="bulk.xlsx",
			column_map={"email": "Recipient Email", "subject": "Custom Subject", "content": "Body"},
		)
		self.assertEqual(preview["summary"]["matched_count"], 22)

		mock_acc = MagicMock()
		with (
			patch(
				"frappe.email.doctype.email_account.email_account.EmailAccount.find_outgoing",
				return_value=mock_acc,
			),
			patch("frappe.enqueue") as mock_enqueue,
		):
			res = send_personalized_bulk_email(
				doctype="Contact",
				names=contacts,
				import_token=preview["import_token"],
			)
			self.assertTrue(res["queued"])
			self.assertEqual(res["total"], 22)
			mock_enqueue.assert_called_once()

	def test_personalized_bulk_email_daily_allocation_bom_and_int_ids(self):
		"""My Tasks (CRM Daily Allocation) autoincrement int IDs + UTF-8 BOM + linked Contact email resolution."""
		import base64
		from unittest.mock import MagicMock, patch

		from crm.api.daily_allocation import preview_personalized_bulk_email, send_personalized_bulk_email

		frappe.set_user("Administrator")
		suffix = frappe.generate_hash(length=6)
		c1 = self._create_test_contact("Alloc1", f"alloc1.{suffix}@example.com")
		c2 = self._create_test_contact("Alloc2", f"alloc2.{suffix}@example.com")
		# c3 has email only in Contact Email child table (not on Contact.email_id or Allocation.email)
		c3_doc = frappe.get_doc(
			{
				"doctype": "Contact",
				"first_name": "Alloc3",
				"email_ids": [{"email_id": f"alloc3.{suffix}@example.com", "is_primary": 1}],
			}
		).insert(ignore_permissions=True)
		c4 = self._create_test_contact("Alloc4", f"alloc4.{suffix}@example.com")

		def _make_alloc(contact_name, email_val=""):
			return frappe.get_doc(
				{
					"doctype": "CRM Daily Allocation",
					"assigned_to": "Administrator",
					"allocated_by": "Administrator",
					"allocation_date": frappe.utils.today(),
					"status": "To Do",
					"contact": contact_name,
					"email": email_val,
				}
			).insert(ignore_permissions=True)

		a1 = _make_alloc(c1, f"alloc1.{suffix}@example.com")
		a2 = _make_alloc(c2, "")  # resolves via Contact.email_id
		a3 = _make_alloc(c3_doc.name, "")  # resolves via Contact Email child table
		a4 = _make_alloc(c4, f"alloc4.{suffix}@example.com")

		# Pass integer IDs just like MyTasks.vue selectedTaskIds
		int_ids = [int(a1.name), int(a2.name), int(a3.name), int(a4.name)]

		# UTF-8 BOM + mixed casing + whitespace + zero-width space + duplicate + unselected row
		csv_text = (
			"\ufeffEmail Address,Subject,Email Content\n"
			f"  ALLOC1.{suffix.upper()}@EXAMPLE.COM\u200b ,Subj 1,Hi One\n"
			f"alloc2.{suffix}@example.com,Subj 2,Hi Two\n"
			f"alloc2.{suffix}@example.com,Subj 2 Dup,Duplicate row\n"
			f"alloc3.{suffix}@example.com,Subj 3,Hi Three\n"
			f"alloc4.{suffix}@example.com,Subj 4,Hi Four\n"
			f"unselected.{suffix}@example.com,No Send,Should never be sent\n"
		)
		b64_csv = base64.b64encode(csv_text.encode("utf-8")).decode("ascii")

		preview = preview_personalized_bulk_email(
			doctype="CRM Daily Allocation",
			names=int_ids,
			file_content_b64=b64_csv,
			filename="CRM Lead (1).csv",
		)
		summary = preview["summary"]
		self.assertEqual(summary["total_crm_selected"], 4)
		self.assertEqual(summary["matched_count"], 4)
		self.assertEqual(summary["skipped_not_in_file"], 0)
		self.assertEqual(summary["skipped_duplicate"], 1)
		self.assertEqual(summary["invalid_rows_count"], 0)
		self.assertEqual(summary["not_in_crm_count"], 1)

		mock_acc = MagicMock()
		mock_acc.email_id = "sender@example.com"
		with (
			patch(
				"frappe.email.doctype.email_account.email_account.EmailAccount.find_outgoing",
				return_value=mock_acc,
			),
			patch("frappe.core.doctype.communication.communication.Communication.send_email") as mock_send,
		):
			res = send_personalized_bulk_email(
				doctype="CRM Daily Allocation",
				names=int_ids,
				import_token=preview["import_token"],
				request_id=f"req-alloc-{suffix}",
			)
			self.assertEqual(res["sent"], 4)
			self.assertEqual(mock_send.call_count, 4)
			sent_emails = [r["email"] for r in res["results"] if r["status"] == "Sent"]
			self.assertEqual(len(sent_emails), 4)
			self.assertNotIn(f"unselected.{suffix}@example.com", sent_emails)
